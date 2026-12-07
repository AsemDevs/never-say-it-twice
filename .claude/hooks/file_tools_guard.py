"""PreToolUse guard on Bash: file work goes through the file tools (CLAUDE.md, "Files go through the file tools").

Denies sed and awk, inline python (`-c`, or a program fed on stdin), `perl -e`/`-p`/`-i`, and shell variables, with
a pointer to Read, Grep, Edit and Write. Also denies `cd` and a variable set for a command (NAME=value, env, export; "Never `cd`"),
which the allow rules can't match, so they stop on a permission prompt; the reason says how to rewrite the command. Commands are matched at command position only (the first word of each
simple command, also after a pipe, `$(`, a backtick, xargs/env-style wrappers, `find -exec` and `sh -c`), never as
a substring, so a commit message or `grep -n sed file` passes.

It is a nudge, not a boundary: misses are accepted, and it fails open. If it crashes it says so on stderr and allows,
so it can never block ./test or git (DECISIONS.md, "Repo setup")."""

import json
import os
import re
import sys

EDITORS = {"sed", "gsed", "awk", "gawk", "nawk", "mawk"}
PYTHON = re.compile(r"^python(3(\.\d+)?)?$")
SHELLS = {"sh", "bash", "zsh", "dash"}
# Wrappers that run the next word as a command, and their options that take a separate value.
WRAPPERS = {
    "xargs": {"-n", "-I", "-L", "-P", "-s", "-E", "-d", "-a"},
    "env": {"-u", "-S", "-C"},
    "command": set(),
    "exec": {"-a"},
    "time": set(),
    "nice": {"-n"},
    "nohup": set(),
    "sudo": {"-u", "-g", "-h", "-p", "-C"},
}
# Shell keywords that come before a command in its position: `if sed …`, `then sed …`, `! awk …`, `{ sed …; }`.
KEYWORDS = {"if", "then", "elif", "else", "do", "while", "until", "!", "{"}
ASSIGNMENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
VAR_CHARS = r"[A-Za-z_0-9{?#@*!$-]"  # what may follow `$` in a variable: a name, `{`, a digit or a special one
VAR_START = re.compile(VAR_CHARS)
BODY_VAR = re.compile(r"(?<!\\)\$" + VAR_CHARS)
POINTER = (
    "Use Read to look at a file, Grep to search (plain grep when there's no Grep tool), and Edit or Write to change "
    "one. A check that needs python goes in a script in the repo, run as a file. Write values out in full instead of "
    "shell variables."
)
# The allow rules match a command by its first words, so these stop on a permission prompt the person has to click
# (the person's call, 7 Dec): each reason says how to rewrite the command, so the session fixes it itself.
CD = "cd"
ENV = "a variable set for the command (NAME=value, env or export)"
FIXES = {
    CD: "Never cd: run commands from the repo root as plain `./test`, `git status` and so on, and use `git -C` and "
    "absolute paths for another folder.",
    ENV: "Don't set a variable for a command (NAME=value, env NAME=value or export NAME=value): run it plainly. If "
    "it truly needs the variable, put that in a script in the repo and run the script.",
}


class Command:
    def __init__(self, piped):
        self.words = []
        self.stdin = piped  # stdin comes from a pipe, a redirect or a heredoc
        self.heredocs = []  # the bodies of its heredocs, for a shell that runs one


class Scanner:
    """A small shell reader: just enough to find command positions, quoting and heredocs. Never raises on odd
    input; an unclosed quote simply runs to the end."""

    def __init__(self, text):
        self.s = text
        self.i = 0
        self.commands = []
        self.variables = []

    def peek(self, n=0):
        j = self.i + n
        return self.s[j] if j < len(self.s) else ""

    def run(self, stop=None):
        """Read commands until the end, or until an unmatched `)` when stop is set (inside `$(`)."""
        cmd = Command(piped=False)
        word, in_word, quoted = [], False, False
        # What the next word is, when not an argument: "file" (a redirect's target), "<<" or "<<-" (a heredoc's
        # delimiter; <<- strips leading tabs)
        target = None
        heredocs = []  # (delimiter, quoted, strip_tabs, its command), read at the next newline
        depth = 0

        def end_word():
            nonlocal word, in_word, quoted, target
            if in_word:
                text = "".join(word)
                if target is None:
                    cmd.words.append(text)
                elif target in ("<<", "<<-"):
                    heredocs.append((text, quoted, target == "<<-", cmd))
                target = None
            word, in_word, quoted = [], False, False

        def end_command(piped):
            nonlocal cmd
            end_word()
            if cmd.words:
                self.commands.append(cmd)
            cmd = Command(piped=piped)

        while self.i < len(self.s):
            c = self.s[self.i]
            if c == ")" and depth == 0 and stop == ")":
                end_command(False)
                self.i += 1
                return
            if c in " \t":
                end_word()
                self.i += 1
            elif c == "\n":
                end_command(False)
                self.i += 1
                for delim, q, strip, owner in heredocs:
                    owner.heredocs.append(self.read_heredoc(delim, q, strip))
                heredocs = []
            elif c == "#" and not in_word:
                while self.i < len(self.s) and self.s[self.i] != "\n":
                    self.i += 1
            elif c in ";&|":
                if c == "&" and self.peek(1) == ">":  # &> and &>>: redirect stdout and stderr
                    end_word()
                    self.i += 3 if self.peek(2) == ">" else 2
                    target = "file"
                    continue
                pair = self.s[self.i : self.i + 2]
                self.i += 2 if pair in ("&&", "||", ";;", "|&") else 1
                end_command(piped=c == "|" and pair != "||")
            elif c in "<>":
                if in_word and word and "".join(word).isdigit() and not quoted:  # 2> and the like
                    word, in_word = [], False
                end_word()
                op = self.redirect_op()
                if op in ("<<", "<<-"):
                    target = op
                    cmd.stdin = True
                else:
                    target = "file"
                    if op.startswith("<"):
                        cmd.stdin = True
            elif c == "(":
                end_command(False)
                depth += 1
                self.i += 1
            elif c == ")":
                end_command(False)
                depth = max(depth - 1, 0)
                self.i += 1
            elif c == "\\":
                if self.peek(1) == "\n":
                    self.i += 2
                else:
                    word.append(self.peek(1))
                    in_word, quoted = True, True
                    self.i += 2
            elif c == "'":
                end = self.s.find("'", self.i + 1)
                end = len(self.s) if end < 0 else end
                word.append(self.s[self.i + 1 : end])
                in_word, quoted = True, True
                self.i = end + 1
            elif c == '"':
                self.i += 1
                word.append(self.double_quoted())
                in_word, quoted = True, True
            elif c == "`":
                self.backticks()
                in_word = True
            elif c == "$":
                word.append(self.dollar())
                in_word = True
            else:
                word.append(c)
                in_word = True
                self.i += 1
        end_command(False)  # a heredoc with no newline after its line has no body to read

    def redirect_op(self):
        for op in ("<<<", "<<-", "<<", "<>", "<&", "<", ">>", ">&", ">|", ">"):
            if self.s.startswith(op, self.i):
                self.i += len(op)
                return op
        self.i += 1
        return self.s[self.i - 1]

    def read_heredoc(self, delim, quoted, strip_tabs):
        """Reads the body up to the delimiter line and returns it; an unquoted body's variables are recorded."""
        lines = []
        while self.i < len(self.s):
            end = self.s.find("\n", self.i)
            end = len(self.s) if end < 0 else end
            line = self.s[self.i : end]
            self.i = end + 1
            if (line.lstrip("\t") if strip_tabs else line) == delim:
                break
            lines.append(line)
            if not quoted:
                self.variables.extend(m.group(0) for m in BODY_VAR.finditer(line))
        return "\n".join(lines)

    def double_quoted(self):
        out = []
        while self.i < len(self.s):
            c = self.s[self.i]
            if c == '"':
                self.i += 1
                break
            if c == "\\" and self.peek(1) in '"\\$`\n':
                out.append(self.peek(1))
                self.i += 2
            elif c == "$":
                out.append(self.dollar(in_double=True))
            elif c == "`":
                self.backticks()
            else:
                out.append(c)
                self.i += 1
        return "".join(out)

    def dollar(self, in_double=False):
        """At a `$`: a command substitution is read as commands; a variable is recorded. Returns literal text."""
        nxt = self.peek(1)
        if nxt == "(":
            self.i += 2
            self.run(stop=")")
            return ""
        if nxt == "'" and not in_double:  # $'...': ANSI-C quoting, literal for us
            end = self.i + 2
            while end < len(self.s) and self.s[end] != "'":
                end += 2 if self.s[end] == "\\" else 1
            text = self.s[self.i + 2 : end]
            self.i = end + 1
            return text
        if nxt and VAR_START.match(nxt):
            if nxt == "{":
                end = self.s.find("}", self.i)
                end = len(self.s) - 1 if end < 0 else end
            elif NAME.match(nxt):
                m = NAME.match(self.s, self.i + 1)
                end = m.end() - 1 if m else self.i + 1
            else:
                end = self.i + 1
            self.variables.append(self.s[self.i : end + 1])
            self.i = end + 1
            return ""
        self.i += 1
        return "$"

    def backticks(self):
        end = self.i + 1
        while end < len(self.s) and self.s[end] != "`":
            end += 2 if self.s[end] == "\\" else 1
        inner = Scanner(self.s[self.i + 1 : end])
        inner.run()
        self.commands.extend(inner.commands)
        self.variables.extend(inner.variables)
        self.i = end + 1


def skip_options(words, takes_value):
    """Index of the first word after the options, skipping a value for options that take one."""
    i = 0
    while i < len(words) and words[i].startswith("-") and words[i] != "-":
        i += 2 if words[i] in takes_value else 1
    return i


def python_reason(args, stdin):
    i = 0
    while i < len(args):
        a = args[i]
        if a == "-":
            return "python fed on stdin (python3 -)"
        if a.startswith("--"):
            i += 1
            continue
        if not a.startswith("-"):
            return None  # a script file
        for j, letter in enumerate(a[1:], start=1):
            if letter == "c":
                return "inline python (python3 -c)"
            if letter == "m":
                return None  # a module, e.g. python3 -m unittest
            if letter in "WX":
                i += 0 if a[j + 1 :] else 1  # the value is the rest of the word, or the next word
                break
        i += 1
    if stdin:
        return "python fed on stdin (a heredoc, redirect or pipe)"
    return None


def perl_reason(args):
    for a in args:
        if not a.startswith("-") or a == "--":
            return None
        for letter in a[1:]:
            if letter in "eEpi":
                return f"perl {a}"
            if letter in "IMmxCdDV":
                break  # the rest of the word is this option's value (-l and -0 take digits only)
    return None


def shell_reason(args, heredocs):
    """`sh -c STRING` (also `-lc`, `-ec`): the string is checked as a command. A shell reading a heredoc as its
    script: the body is."""
    with_c = False
    i = 0
    while i < len(args):
        a = args[i]
        if a in ("-o", "+o", "-O", "+O", "--rcfile", "--init-file"):
            i += 2  # these take a value: -o pipefail
            continue
        if a.startswith("--"):
            pass  # a long option: --login, --norc
        elif a[:1] in ("-", "+"):
            with_c = with_c or "c" in a[1:]
        elif with_c:
            return "; ".join(reasons(a)) or None
        else:
            return None  # a script file
        i += 1
    return "; ".join(r for body in heredocs for r in reasons(body)) or None


def position_reason(words):
    """CD or ENV when this simple command starts with `cd`/`pushd` or a NAME=value word (after shell keywords), or
    sets one through `env NAME=value …` or `export NAME=value`, which no allow rule matches either."""
    while words and words[0] in KEYWORDS:
        words = words[1:]
    if not words:
        return None
    if ASSIGNMENT.match(words[0]):
        return ENV
    name, args = os.path.basename(words[0]), words[1:]
    if name in ("cd", "pushd"):
        return CD
    if name == "env":
        rest = args[skip_options(args, WRAPPERS["env"]) :]
        if rest and ASSIGNMENT.match(rest[0]):
            return ENV
    if name == "export" and any(ASSIGNMENT.match(a) for a in args):
        return ENV
    return None


def command_reason(words, stdin, heredocs=()):
    while words and (ASSIGNMENT.match(words[0]) or words[0] in KEYWORDS):
        words = words[1:]
    if not words:
        return None
    name = os.path.basename(words[0])
    args = words[1:]
    if name == "command" and args[:1] in (["-v"], ["-V"]):
        return None  # only asks whether a command exists
    if name in WRAPPERS:
        rest = args[skip_options(args, WRAPPERS[name]) :]
        if name == "env":
            while rest and ASSIGNMENT.match(rest[0]):
                rest = rest[1:]
        return command_reason(rest, stdin, heredocs)
    if name in EDITORS:
        return name
    if PYTHON.match(name):
        return python_reason(args, stdin)
    if name == "perl":
        return perl_reason(args)
    if name in SHELLS:
        return shell_reason(args, heredocs)
    if name == "find":
        for i, a in enumerate(args):
            if a in ("-exec", "-execdir", "-ok", "-okdir"):
                found = command_reason(args[i + 1 :], False)
                if found:
                    return found
    return None


def reasons(command):
    """What the command uses that the rule sends to the file tools: a list of short phrases, empty when nothing."""
    scanner = Scanner(command)
    scanner.run()
    found = []
    for cmd in scanner.commands:
        for reason in (position_reason(cmd.words), command_reason(cmd.words, cmd.stdin, cmd.heredocs)):
            # a shell's string comes back as one joined reason ("cd; sed"): split it, so each kind gets its fix
            for part in (reason or "").split("; "):
                if part and part not in found:
                    found.append(part)
    if scanner.variables:
        names = ", ".join(sorted(set(scanner.variables)))
        found.append(f"shell variables ({names})")
    return found


def decide(command):
    found = reasons(command)
    if not found:
        return None
    fixes = [FIXES[r] for r in (CD, ENV) if r in found]
    if any(r not in FIXES for r in found):
        fixes.append(POINTER)
    return f"File-tools rule (CLAUDE.md): this command uses {'; '.join(found)}. {' '.join(fixes)}"


def main():
    try:
        reason = decide((json.load(sys.stdin).get("tool_input") or {}).get("command", ""))
    except Exception as e:  # noqa: BLE001  fails open by design: a nudge must never block ./test or git
        print(f"file_tools_guard crashed ({type(e).__name__}: {e}); allowing this command", file=sys.stderr)
        return 0
    if reason:
        json.dump(
            {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": reason,
                }
            },
            sys.stdout,
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
