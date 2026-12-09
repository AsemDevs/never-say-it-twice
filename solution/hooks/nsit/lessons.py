"""Learning from a failed command (DECISIONS, Failures, lessons and blocks): a Bash command fails, then a *different*
command works in the same turn, or in the next turn of the same session when the first ended with no tag. The PostToolUse hook then reminds Claude once, and Claude decides in its closing tag
whether the two do the same job; the Stop hook writes the source ("learned from a failure: X failed, Y worked") from
this record, never from Claude's words (DECISIONS, Source).

What a call ran, and whether it worked, is read only from a few call shapes (read_call); any other call teaches
nothing. Guessing which command of a longer line the exit code belongs to is error-prone, so a missed lesson is the
accepted cost.

The turn's record is `sessions/<session_id>.lessons.json` in the plugin data folder, next to the prompt note and
keyed by the note's prompt_id, so a new prompt starts a new record; it takes along only the last turn's failures still
open, when that turn ended with no tag (load). It holds scrubbed commands only: the failure's
error text is read to skip network-like failures (DNS, timeouts, refused or reset connections, 5xx) and is never
kept, because it can hold anything the command printed (DECISIONS, Secrets).

"The same command" means the failing command's guard, `Bash(<failing>*)`, would match it: `make test 2>&1 | tail`
after `make test` failed is a blip, not a lesson, and a guard learned from the pair would block it anyway.
"""

import contextlib
import hashlib
import json
import os
import re

from . import guards, scrub, store

MAX_FAILURES = 10
MAX_WORKED = 5
MAX_COMMAND = 200

_NETWORK = re.compile(
    r"could not resolve|name or service not known|nodename nor servname|name resolution|getaddrinfo"
    r"|\benotfound\b|\beai_again\b|connection (?:refused|reset|timed out|aborted|closed)|\beconn\w+|\betimedout\b"
    r"|network is unreachable|no route to host|failed to connect|unable to connect|network (?:request|error)"
    r"|\btimed out\b|\b(?:read|connect)timeout(?:error)?\b|\bssl(?:error|: )|certificate verify failed|tls handshake"
    r"|bad gateway|service unavailable|gateway time-?out|internal server error|too many requests"
    r"|(?:returned error|http error|status(?: code)?)[: ]+5\d\d\b|\b5\d\d (?:server error|bad gateway)",
    re.IGNORECASE,
)
# Read-only looks: never the command that worked or failed, and the only commands a call may start with (`;` after)
_LOOKS = frozenset(
    {
        "echo", "printf", "cat", "ls", "head", "tail", "less", "more", "pwd", "which", "type", "wc", "grep", "egrep",
        "fgrep", "rg", "find", "file", "stat", "tree", "date", "true", "false", ":", "sleep", "clear", "sort", "uniq",
    }
)  # fmt: skip
_GIT_LOOKS = frozenset({"status", "log", "diff", "show", "branch", "rev-parse", "remote"})
# A version check is a look too: `python3 --version`, `node -V`
_VERSION_FLAGS = frozenset({"--version", "-V"})
# Never the command: setup steps, and words that open or close a compound command
_NOT_COMMANDS = frozenset(
    {"cd", "export", "set", "source", ".", "for", "while", "until", "if", "then", "else", "elif", "fi", "do", "done"}
    | {"case", "esac", "select", "function", "exec", "eval", "time", "nohup", "env", "sudo", "xargs"}
)
_ASSIGN = re.compile(r"[A-Za-z_][A-Za-z0-9_]*=\S*")
# One simple command: no separator, pipe, redirect, substitution, group, escape or line break (quotes are fine)
_SIMPLE = r"[^;&|<>`$(){}\\\n]+?"
_ECHO_ARG = r"""(?:"[^"$\n]*\$\?[^"$\n]*"|[^\s"';&|$]*\$\?[^\s"';&|$]*)"""
# The one shape a whole call is read in (_read_one): read-only looks each ended by `;` (a look may pipe to looks:
# `grep x f | head;`), an optional env load `set -a; . FILE; set +a;` (_LOAD), an optional `cd <dir> &&`,
# one simple command, an optional ` 2>&1`, an optional `| tail -N`, `| head -N` or `| grep …`, and after tail an optional
# `; echo "exit=$?"`, which shows tail's code, not the command's, so it is never trusted
# The looks are split off at `;` in code first (_read_one), so these patterns each see one command and can't
# backtrack across a long line (one regex for the whole line took 20.9 s on one input)
_CALL = re.compile(
    r"\s*(?P<cd>cd\s+[^\s;&|<>`$(){}\\]+\s*&&\s*)?(?P<cmd>" + _SIMPLE + r")"
    r"(?:\s+2>&1)?(?:\s*\|\s*(?:tail\s+(?:-n\s*|-)(?P<n>[1-9]\d{0,4})|head\s+(?:-n\s*|-)(?P<h>[1-9]\d{0,4})"
    r"|(?P<g>grep(?:[ \t]+[^\s;&|<>`$(){}\\'\"]+)+)))?\s*"
)
_TAIL_ECHO = re.compile(r"\s*;\s*echo\s+(?P<arg>" + _ECHO_ARG + r")\s*$")
# After `X | tail -N`, `; echo "…${PIPESTATUS[0]}…"` shows X's own code, not tail's. In zsh
# PIPESTATUS is empty, so its line shows no code and the call teaches nothing.
_PIPESTATUS = "${PIPESTATUS[0]}"
_STATUS_ARG = r"""(?:"[^"$\n]*\$\{PIPESTATUS\[0\]\}[^"$\n]*"|[^\s"';&|$]*\$\{PIPESTATUS\[0\]\}[^\s"';&|$]*)"""
_TAIL_STATUS = re.compile(r"\s*;\s*echo\s+(?P<arg>" + _STATUS_ARG + r")\s*$")
_LOOK_STAGE = re.compile(r"[^;&<>`$(){}\\\n|]+")
# One `X; echo "exit=$?"` pair, X one simple command: the echo shows X's own exit code
_PAIR = re.compile(r"\s*(?P<cmd>" + _SIMPLE + r")(?:\s+2>&1)?\s*;\s*echo\s+(?P<arg>" + _ECHO_ARG + r")\s*(?:;|$)")
_TICKED = re.compile(r"`([^`\n]+)`")
# The middle of the env load `set -a; . FILE; set +a;` (or `source FILE`), one plain path
_LOAD = re.compile(r"\s*(?:\.|source)\s+[^\s;&|<>`$(){}\\'\"]+\s*")
# A line that says a command failed, as make, Python, unittest, pytest, npm, git and the shell print it
_FAILED_OUTPUT = re.compile(
    r"^make(?:\[\d+\])?: \*\*\* .*\bError \d+|^Traceback \(most recent call last\):|^(?:error|fatal)(?:\[\w+\])?:"
    r"|^FAILED\b|^FAIL\b|^npm (?:ERR!|error)|: command not found$|: No such file or directory$"
    # pytest, jest and vitest counts, pytest and vitest errors; mocha; TAP (bats, node --test); go; cargo; tsc; gradle
    r"|\b[1-9]\d* failed\b|\b[1-9]\d* errors?\b|^[ \t]*[1-9]\d* failing\b|^not ok\b|^# fail [1-9]|^--- FAIL"
    r"|^test result: FAILED|\berror TS\d+|^BUILD FAILED"
    # node --test's spec reporter (`npm test` with tsx --test or node --test), and node 20's TAP one, its default when
    # the output isn't a terminal, as under a pipe; a timed-out test is cancelled, and fails
    r"|^ℹ fail [1-9]|^[ℹ#] cancelled [1-9]"
    # make with no such target, python with no such module (`python3 -m pytest`, or an import), and zsh's command not
    # found, as Claude Code's shell (`(eval):1:`) and a plain zsh print it (the person's call, 9 Dec)
    r"|^make(?:\[\d+\])?: \*\*\* No rule to make target |^\S*python[\d.]*: No module named \S+$"
    r"|^ModuleNotFoundError: No module named |(?:^|: )command not found: \S+$",
    re.MULTILINE | re.IGNORECASE,
)
# What a head or grep pipe is read for: only that the command didn't run (the person's call, 9 Dec: "like Missing
# script or npm ERR"). grep keeps exactly the lines it is asked for, so a passing run's own error-worded lines
# (`grep -i fail` on a test named after failing, `docker logs | grep error`) would read as a failure
# Only the lines that say so: a missing script, or nothing for npx to run. A bare `npm error` or `npm ERR!` line is
# printed for any failing script, a test that failed on the code too (npm 6's `code ELIFECYCLE`, a workspace run's
# `Lifecycle script … failed`), so it isn't read (the third round, 9 Dec)
_DID_NOT_RUN = re.compile(
    r"^(?:npm (?:ERR!|error) )?missing script: |^npm (?:ERR!|error) could not determine executable to run",
    re.MULTILINE | re.IGNORECASE,
)
# the package runners whose own failure prints those npm lines
_NPM_LIKE = ("npm", "npx", "yarn", "pnpm")


def _did_not_run(command, shown):
    """Whether the lines say `command` itself didn't run: a missing-script line only when the command is npm or a
    runner like it, and "command not found" only for the command's own program, in bash's wording (`x: command not
    found`) or zsh's, the default on macOS (`command not found: x`). Logs a command prints (`docker logs`, `gh run view
    --log`) hold other processes' npm errors (the unit's fix check, 9 Dec)."""
    program = command.split()[0] if command.split() else ""
    if program in _NPM_LIKE and _DID_NOT_RUN.search(shown):
        return True
    name = re.escape(program)
    bash_or_zsh = r"(?:^|: )" + name + r": command not found$|(?:^|: )command not found: " + name + r"$"
    return bool(re.search(bash_or_zsh, shown, re.MULTILINE))


# A line that says a test run passed (unittest, pytest, jest, vitest, mocha, go test, cargo, node --test's spec and
# node 20's TAP summary).
# A piped call counts as worked only with one of these and no _FAILED_OUTPUT line in what tail kept.
# jest and vitest by their suite and file lines, which come first: a `Tests … passed` line kept alone may follow a
# suite that failed to run, cut off by tail. go's line has tabs, so TAP's `ok 1 …` isn't it.
_PASSED_OUTPUT = re.compile(
    r"^OK\b|^=* ?\d+ passed\b|^Test Suites:[ \t]+\d+ passed, \d+ total|^[ \t]*Test Files[ \t]+\d+ passed \("
    r"|^[ \t]*\d+ passing\b|^ok +\t\S+\t|^PASS$|^test result: ok\.|^[ℹ#] pass [1-9]\d*$",
    re.MULTILINE,
)


def network_like(error):
    """Whether a failure's error text reads as the network's fault, not the command's: nothing is learned from it."""
    return isinstance(error, str) and bool(_NETWORK.search(error))


def denies(parsed, command):
    """Whether a parsed guard would deny the Bash `command`."""
    return guards.matches(parsed, "Bash", {"command": command}, os.sep)


def _look(words):
    return (
        words[0] in _LOOKS
        or (words[0] == "git" and len(words) > 1 and words[1] in _GIT_LOOKS)
        or (len(words) == 2 and words[1] in _VERSION_FLAGS)
    )


def _looks(text):
    """Whether `text` is only read-only looks, joined by `&&` or piped to looks (`grep x f | head && ls`)."""
    if "'" in text or '"' in text:
        return False
    for piece in text.split("&&"):
        for stage in piece.split("|"):
            if not (_LOOK_STAGE.fullmatch(stage) and stage.split() and _look(stage.split())):
                return False
    return True


def _after_looks(text):
    """(the part after leading `look && look &&`, whether there were any) for one `;`-free part. The looks run first, so
    a non-zero code after them may be a look's own: a `grep -q` fails quietly, a `cat` may show the command's own old
    log. So after them only a 0, where every part ran, counts."""
    if "&&" not in text:
        return text, False
    head, _, last = text.rpartition("&&")
    return (last, True) if _looks(head) else (text, False)


def _kept(text):
    """A simple command as it is kept: without leading `NAME=value` words, scrubbed, on one line, without backticks
    (it is shown in them); None for a look, a setup step or a shell keyword."""
    words = text.split()
    while words and _ASSIGN.fullmatch(words[0]):
        words.pop(0)
    if not words or words[0] in _NOT_COMMANDS or _look(words):
        return None
    return " ".join(scrub.scrub(" ".join(words)).replace("`", "").split())[:MAX_COMMAND] or None


def _bare(arg):
    """An echo's argument without its double quotes."""
    return arg[1:-1] if arg[:1] == '"' else arg


def _echo_line(arg):
    """The pattern of the line an exit echo prints, its code as the one group."""
    return re.compile(r"\s*" + r"(\d+)".join(re.escape(p) for p in _bare(arg).split("$?")) + r"\s*")


def _pair_at(command, pos):
    """The `X; echo "…$?…"` pair at `pos` as (match, whether `look && …` came before X), or None. X may follow
    `look && look &&`."""
    m = _PAIR.match(command, pos)
    if m:
        return m, False
    semi = command.find(";", pos)
    if semi < 0:
        return None
    part = command[pos:semi]
    _, anded = _after_looks(part)
    if not anded:
        return None
    m = _PAIR.match(command, pos + part.rindex("&&") + 2)
    return (m, True) if m else None


def _read_pairs(command, output):
    """(codes, rest, lines after the last echoed line) for a call that starts with `X; echo "…$?…"` pairs: X's code
    is read from its echo's own line, in order. Parts of only read-only looks may come before a pair. The output
    must hold exactly as many lines matching an echo as there are echoes, each with one code, or nothing is trusted:
    (None, "", []). After `look &&` only a 0 counts (_after_looks): a non-zero code there means nothing is trusted.
    No pairs: ([], command, its lines)."""
    pairs, pos, scan = [], 0, 0
    while True:
        found = _pair_at(command, scan)
        if found:
            m, anded = found
            pairs.append((_kept(m.group("cmd")), _echo_line(m.group("arg")), anded))
            pos = scan = m.end()
            continue
        semi = command.find(";", scan)
        if semi < 0 or not _looks(command[scan:semi]):
            break
        scan = semi + 1  # a part of looks only: read past it, but it isn't taken unless a pair follows
    lines = output.splitlines()
    if not pairs:
        return [], command, lines
    if sum(1 for x in lines if any(p.fullmatch(x) for _, p, _ in pairs)) != len(pairs):
        return None, "", []
    codes, at = [], 0
    for kept, pattern, anded in pairs:
        hit = None
        while hit is None and at < len(lines):
            hit, at = pattern.fullmatch(lines[at]), at + 1
        if hit is None or len(set(hit.groups())) != 1:
            return None, "", []
        code = int(hit.group(1))
        if anded and code:
            return None, "", []
        if kept:
            codes.append((kept, code))
    return codes, command[pos:].strip(), lines[at:]


def _env_load(before):
    """Whether the `;` parts before the last one end in the env load `set -a; . FILE; set +a`."""
    return (
        len(before) >= 3
        and before[-3].strip() == "set -a"
        and _LOAD.fullmatch(before[-2]) is not None
        and before[-1].strip() == "set +a"
    )


# Setup parts before the command (the person's call, 9 Dec): `cd <dir>` and `export NAME=value …`, each ended by `&&`
# or `;`, with a value that holds plain words and `$NAME` or `${NAME}` only (`export PATH=/x/bin:$PATH`)
_SETUP_DIR = r"cd\s+[^\s;&|<>`$(){}\\]+"
_SETUP_VALUE = r"(?:[^\s;&|<>`$(){}\\'\"]|\$[A-Za-z_]\w*|\$\{[A-Za-z_]\w*\})*"
_SETUP_EXPORT = r"export(?:\s+[A-Za-z_]\w*=" + _SETUP_VALUE + r")+"
_SETUP = re.compile(r"(?:\s*(?:" + _SETUP_DIR + "|" + _SETUP_EXPORT + r")\s*(?:&&|;))+")
# A cd or an export that failed, as bash (`bash: line 1: cd: app: No such file or directory`) and zsh
# (`zsh:cd:1: no such file or directory: app`, `zsh:export:1: not an identifier: 1x`) print it
_SETUP_FAILED = re.compile(r"(?:^|[\s:])(?:cd|export)(?::\d+)?: ", re.MULTILINE)


def _without_setup(text, output):
    """(the call after its leading setup parts, whether it had any), or (None, True) when the output shows a setup
    part failed: after a failed `cd x;` the command runs in another folder, after a failed `cd x &&` not at all."""
    m = _SETUP.match(text)
    if not m:
        return text, False
    return (None if _SETUP_FAILED.search(output) else text[m.end() :]), True


_SETUP_CD = re.compile(r"(?:^|&&|;)\s*cd\s+([^\s;&|<>`$(){}\\]+)\s*(?=&&|;)")


def starts_with_setup(command):
    """Whether a call starts with setup parts the reader skips (_without_setup)."""
    return isinstance(command, str) and _SETUP.match(command) is not None


def folder(command, cwd, root):
    """The folder a call's command ran in, from the `cd <dir>` setup parts skipped at its start (_without_setup), as a
    path relative to the project `root` (the person's call, 9 Dec: "keep the folder. when a cd is skipped, the lesson
    says which folder the command ran in"). The cds are followed from the call's `cwd` (the root when it has none):
    relative ones joined, an absolute or `~` one starting over. None with no cd, with no root, when they end at the
    root itself, or outside the project: an absolute path never reaches a rule file, where a home path would be
    committed (audit's review). `cd -` isn't followed."""
    m = _SETUP.match(command) if isinstance(command, str) else None
    if not m or not isinstance(root, str) or not os.path.isabs(root):
        return None
    where = cwd if isinstance(cwd, str) and os.path.isabs(cwd) else root
    found = False
    for d in _SETUP_CD.findall(m.group(0)):
        d = os.path.expanduser(d.strip("'\""))
        where, found = os.path.join(where, d), True  # an absolute d starts over
    rel = guards.project_relative(where, root) if found else None
    return scrub.scrub(rel) if rel else None


def _failed_again(text, part, lines):
    """Whether the first part of a `;` chain, in the `X 2>&1 | tail -N` form, shows its own failure: a failure line in
    the output's first N lines, which hold all its tail kept (job 4 failure a, 9 Dec: `make test PYTHON=python3 2>&1 |
    tail -5; python3 tools/run_tests.py 2>&1 | tail -40` reran a failed make test, which failed again, and settled it).
    When it printed fewer than N lines, later parts' lines fill the rest, so a later failure line may count too: the
    failure then stays open, and Claude, reminded, judges whether the pair does the same job."""
    n = part.group("n")
    return bool(n and re.search(r"\s2>&1\s*\|", text) and _FAILED_OUTPUT.search("\n".join(lines[: int(n)])))


def _read_one(text, lines, ok, earlier):
    """(command, code) for a call, or what follows its echo pairs, in the _CALL shape; else None.

    - Plain: the call's own exit code is the command's (ok or not).
    - Setup parts first (_without_setup: `cd <dir> &&`, `export PATH=…;`): skipped, with nothing else chained after
      them, and with no line in the output from a setup part that failed. A failure after them counts only when the
      output shows it (a failure line in tail's window, a didn't-run line, or a non-zero `${PIPESTATUS[0]}` with a
      failure line before it), since a plain or echoed code may be the setup's.
    - `| tail -N`: the pipe exits with tail's code, so the kept lines decide: an error line (_FAILED_OUTPUT) means
      it failed, a clear success line (_PASSED_OUTPUT) and no error line means it worked, and neither teaches
      nothing. `| head -N` and `| grep …` are read for an error line only: one there means it failed, and none teaches
      nothing, since head keeps the wrong end and grep may drop the error. A trailing exit echo after tail is set aside
      with its line; one showing anything but 0 means more than tail's code is in play (`set -o pipefail`
      elsewhere), so the call teaches nothing.
    - `| tail -N; echo "…${PIPESTATUS[0]}…"`: the code on the echo's line, the output's last and only such line, is the
      command's own; a non-zero one after a cd teaches nothing.
    - `look && look && X`: the parts before may be looks joined by `&&` too. After them only a worked X counts
      (_after_looks): a call that failed or a non-zero echoed code teaches nothing, and so does any `| tail -N` form.
    - `set -a; . FILE; set +a;` just before the last part loads env values: a setup step,
      dropped like a leading `NAME=value`, and only a worked last part counts, since a failed `.` may be what failed.
      With no command chained before the load, a piped one is judged on its whole window, as a plain call is: any
      error line there and it teaches nothing (judged by its last verdict line, a failed `go test` ending on an `ok`
      line would read as worked). With one chained before it, the chained rule's last verdict line decides, a known
      limit."""
    status = _TAIL_STATUS.search(text)
    echo = None if status else _TAIL_ECHO.search(text)
    body = text[: (status or echo).start()] if status or echo else text
    body, setup = _without_setup(body, "\n".join(lines))
    if body is None or (setup and ";" in body):
        return None  # a setup part failed, or a call between the setup and the command is mixed in
    *before, command = body.split(";")
    if before and ("'" in body or '"' in body):
        return None  # a `;` may sit inside quotes, so where the commands split isn't known
    loaded = _env_load(before)
    if loaded:
        before = before[:-3]
    chained = False
    for i, b in enumerate(before):
        if _looks(b):  # looks, piped to looks or joined by `&&`
            continue
        # a readable call before the last part teaches nothing: its output is mixed in;
        # a cd in it would move the later parts
        part = _CALL.fullmatch(b)
        # a head or grep pipe there is no shape, as before they were read (the unit's review, 9 Dec)
        if part is None or part.group("cd") or part.group("h") or part.group("g") or _kept(part.group("cmd")) is None:
            return None
        chained = True
        if i == 0 and _failed_again(b, part, lines):
            continue  # its own lines say it failed: not a rerun with an unknown result, so it settles nothing
        earlier.append(_kept(part.group("cmd")))  # it ran, with a result no one can read (read_call)
    command, anded = _after_looks(command)
    m = _CALL.fullmatch(command)
    kept = _kept(m.group("cmd")) if m else None
    if kept is None or ((echo or status) and not m.group("n")):
        return None
    if anded and (m.group("cd") or m.group("n") or m.group("h") or m.group("g")):
        # `look && cd x && …`: no shape. `look && X | tail -N`, in every form: a look's lines may fill tail's window,
        # and when a piped look fails `${PIPESTATUS[0]}` is the look's first stage, though X never ran
        return None
    if status:  # `X | tail -N; echo "…${PIPESTATUS[0]}…"`: X's own code, from the echo's one line, last
        pattern = re.compile(
            r"\s*" + r"(\d+)".join(re.escape(p) for p in _bare(status.group("arg")).split(_PIPESTATUS)) + r"\s*"
        )
        hits = [x for x in lines if pattern.fullmatch(x)]
        last = pattern.fullmatch(lines[-1]) if lines else None
        if not ok or len(hits) != 1 or last is None or len(set(last.groups())) != 1:
            return None
        code = int(last.group(1))
        if code and (m.group("cd") or loaded):
            return None  # the code may be the cd's, or the load's
        if code and setup and not any(_FAILED_OUTPUT.search(x) for x in lines[:-1]):
            return None  # after a failed `cd x &&` the code is the cd's: only the command's own lines say it ran
        return kept, code
    if m.group("n"):
        if not ok:
            return None
        if echo:
            last = _echo_line(echo.group("arg")).fullmatch(lines[-1]) if lines else None
            if last is None or len(set(last.groups())) != 1 or int(last.group(1)) != 0:
                return None
            lines = lines[:-1]
        shown = "\n".join(lines[-int(m.group("n")) :])
        if chained:  # the earlier parts' lines may be in the window: the last verdict line is the last part's
            verdict = next(
                (
                    x
                    for x in reversed(lines[-int(m.group("n")) :])
                    if _FAILED_OUTPUT.search(x) or _PASSED_OUTPUT.search(x)
                ),
                "",
            )
            shown = verdict if _FAILED_OUTPUT.search(verdict) or _PASSED_OUTPUT.search(verdict) else ""
        if _FAILED_OUTPUT.search(shown):
            return None if m.group("cd") or loaded else (kept, 1)
        return (kept, 0) if _PASSED_OUTPUT.search(shown) else None
    if m.group("h") or m.group("g"):
        # `| head -N` or `| grep …` (the person's call, 9 Dec): the pipe exits with head's or grep's code, so a line
        # saying the command didn't run (_DID_NOT_RUN) in what it kept means it failed. Never that it worked: head
        # keeps the wrong end and grep may have dropped the error, so no such line teaches nothing
        if not ok or chained or loaded or m.group("cd"):
            return None
        # grep with a file after its pattern reads that file, not the command's output
        if m.group("g") and len([a for a in m.group("g").split()[1:] if not a.startswith("-")]) > 1:
            return None
        shown = "\n".join(lines[: int(m.group("h"))] if m.group("h") else lines)
        return (kept, 1) if _did_not_run(kept, shown) else None
    if setup and not ok and not (anded or loaded or m.group("cd")):
        # the failure hook's error text holds the call's output (main._note_failure), with no line from a setup part
        # that failed (_without_setup): a failure line there makes it the command's own, as `cd svc && make test`
        # (the person's call, 9 Dec: "check cd svc && make test is read")
        return (kept, 1) if any(_FAILED_OUTPUT.search(x) for x in lines) else None
    if (m.group("cd") or anded or loaded or setup) and not ok:
        return None  # the cd, a look before `&&`, the load or a setup part may be what failed
    return kept, 0 if ok else 1


def read_call(command, output="", ok=True):
    """[(command, exit code)] for what a Bash call ran: `ok` is whether the call itself exited 0, `output` its
    stdout and stderr. Read only from the shapes _read_pairs and _read_one take: `X; echo "exit=$?"` pairs first,
    then one call in the _CALL shape after them, or the whole call in that shape. [] when the call teaches nothing.
    Each command is kept scrubbed (_kept). The earlier parts of a `;` chain come first with code None: they ran,
    but their result can't be read, so a failure one of them reruns is settled (settle), never paired."""
    if not isinstance(command, str):
        return []
    output = output if isinstance(output, str) else ""
    codes, rest, lines = _read_pairs(command, output)
    if codes is None:
        return []
    earlier = []
    one = _read_one(rest, lines, ok, earlier) if rest else None
    read = codes + ([(e, None) for e in earlier] + [one] if one else [])
    return read or _then_looks(command, output)


# A quoted word in a look after `;`: single quotes as they are, double quotes with nothing the shell expands inside
_QUOTED = re.compile(r"'[^'\n]*'|\"[^\"$`\\\n]*\"")


def _then_looks(command, output):
    """`X; look …` or `X | tail -N; look …`, read only when every other shape read nothing: [(X, 1)] when the output
    says X itself didn't run (_did_not_run), else []. The second live run (9 Dec): `npm run test:unit 2>&1 | tail -40;
    grep -A15 '"scripts"' package.json` printed npm's Missing script, then `npm test` passed, and nothing was noted,
    since a quote anywhere in a `;` chain made it no shape. The call's exit code is the look's and the look's lines are
    in the output, so it is never read as worked, and only X's own "didn't run" line counts: the output's first line,
    naming X's own script when npm says one is missing.
    X comes before the first `;`, with no quote in it; after it, every `;` part must be read-only looks, with quoted
    words (holding nothing the shell expands) taken as plain words, so a `;` inside quotes splits nothing. Setup parts
    before X are skipped (_without_setup)."""
    command, _ = _without_setup(command, output)
    if command is None:
        return []
    first, semi, rest = command.partition(";")
    if not semi or "'" in first or '"' in first:
        return []
    plain = _QUOTED.sub(" q ", rest)
    if "'" in plain or '"' in plain or not all(_looks(p) for p in plain.split(";") if p.strip()):
        return []
    m = _CALL.fullmatch(first)
    if m is None or m.group("cd") or m.group("h") or m.group("g"):
        return []
    kept = _kept(m.group("cmd"))
    # X's own line only: X runs first, so it is the output's first line; a look's lines come after it and may be a
    # log's, with other runs' npm errors (fix round 2, the unit's fix check: `npm run build; cat old-ci.log`)
    line = next((x for x in output.splitlines() if x.strip()), "")
    script = _MISSING_SCRIPT.search(line)
    if not kept or not _did_not_run(kept, line) or (script and script.group(1) not in kept.split()):
        return []
    return [(kept, 1)]


# the script name npm says is missing: it must be the one X runs
_MISSING_SCRIPT = re.compile(r"missing script: \"?([^\"\s]+)", re.IGNORECASE)


def same(failed, command):
    """Whether `command` is the failing command again: `Bash(<failed>*)` would match one of its simple commands."""
    return denies(("bash", failed + "*"), command)


def guard_for(failed):
    """A lesson's guard, built from the command seen failing, never taken from the tag:
    `Bash(<failed> *)`, which matches it bare or with more words (`make test 2>&1 | tail`) and not `make tests`.
    None when it isn't a usable guard."""
    return guards.clean(f"Bash({failed} *)")


def fresh(prompt_id):
    return {"prompt_id": prompt_id, "failures": []}


def note_failure(record, failed, output="", where=None):
    """Note a failed command, as read_call keeps it (after the network check). `didnt_run` marks one whose output
    says the command itself didn't run (_did_not_run: a missing npm script, the command not found), the kind the
    unpaired ask is for. `where` is the folder it ran in (folder), kept as `in`; the last failure's folder wins. True
    when the record changed."""
    didnt = _did_not_run(failed, output or "")
    for f in record["failures"]:
        if f["command"] == failed:
            # one taken from the last turn that fails again is this turn's now, so it can go on to the next one
            # (fix round 2, the unit's fix check)
            changed = f.pop("carried", None) is not None
            if f.get("in") != where:
                f.pop("in", None)
                f.update({"in": where} if where else {})
                changed = True
            if didnt and not f.get("didnt_run"):
                f["didnt_run"] = True
                return True
            return changed
    if len(record["failures"]) >= MAX_FAILURES:
        return False
    record["failures"].append(
        {
            "command": failed,
            "worked": [],
            **({"in": where} if where else {}),
            **({"didnt_run": True} if didnt else {}),
        }
    )
    return True


def settle(record, ran):
    """A command ran with a result no one can read (an earlier part of a `;` chain): any failure it reruns is
    settled, so it is never paired (`make lint; make test` after make lint failed). True when
    the record changed."""
    changed = False
    for f in record["failures"]:
        if same(f["command"], ran) and not f.get("settled"):
            f["settled"] = changed = True
    return changed


def note_success(record, worked, where=None):
    """Note a command that worked, as read_call keeps it, against each failure it isn't the same as; the last
    MAX_WORKED are kept, since the fix tends to come last. `where` is the folder it ran in (folder), kept in the
    failure's `worked_in`; its last run's folder wins. Returns [(failed, worked)] for each failure paired for the
    first time, which gets the reminder: once per failure per turn."""
    paired = []
    for f in record["failures"]:
        if same(f["command"], worked):
            # the failed command itself works now: nothing to learn, and it can't pair (otherwise "run make lint,
            # then make test" would become a lesson blocking make lint)
            f["settled"] = True
            continue
        if f.get("settled"):
            continue
        if not f["worked"]:
            paired.append((f["command"], worked))
        f["worked"] = ([w for w in f["worked"] if w != worked] + [worked])[-MAX_WORKED:]
        ran_in = {w: d for w, d in (f.get("worked_in") or {}).items() if w in f["worked"] and w != worked}
        ran_in.update({worked: where} if where else {})
        f.pop("worked_in", None)
        f.update({"worked_in": ran_in} if ran_in else {})
    return paired


def _named(text, command):
    """Whether rule text names `command`: in backticks, whole or by its first two words or more; or, for a command
    of two words or more, written out whole, not inside a longer word. `ls` isn't named by "fails", and `make`
    isn't named by `make lint`."""
    want = command.split()
    for span in _TICKED.findall(text):
        got = span.split()
        if got == want or (len(got) >= 2 and want[: len(got)] == got):
            return True
    whole = r"(?<![\w-])" + r"\s+".join(re.escape(w) for w in want) + r"(?![\w-])"
    return len(want) >= 2 and re.search(whole, text) is not None


# The longest run of words a mark covers; a longer command counts as named when its first _MARK_WORDS words are.
_MARK_WORDS = 8
# A longer prompt is marked at both ends, where an instruction sits (a pasted log, then "from now on …"), so the
# note stays small: at most 2 × _MARK_END × _MARK_WORDS run marks, and _MARK_TICKED backticked spans.
_MARK_END = 500
_MARK_TICKED = 200
_EDGE = "`'\"()[]{}<>,;:.!?"
# a rule id as the store gives it (tags._RULE_ID)
_RULE_ID = re.compile(r"r[1-9]\d{0,8}")


def _words(text):
    """Lower-case words, split on spaces and backticks, with punctuation at their edges dropped."""
    out = []
    for w in text.lower().replace("`", " ").split():
        w = w.strip(_EDGE)
        if w:
            out.append(w)
    return out


def _mark(words):
    """A short one-way digest of a run of words: the note keeps these, never the words."""
    # "replace": a lone surrogate in a prompt must not crash the note (a test pins it)
    return hashlib.sha256(" ".join(words).encode("utf-8", "replace")).hexdigest()[:12]


def _path_forms(word):
    """A prompt word as the file path it may name, and that path's file name: without an `@` before it, a `./`, a
    `:12` or `:12:4` line number after it, and with `\\` read as `/` (the one-file ask's review, 8 Dec)."""
    w = word.lower().strip(_EDGE).lstrip("@").replace("\\", "/")
    w = re.sub(r"(?::\d+)+$", "", w)
    while w.startswith("./"):
        w = w[2:]
    return {w, w.rsplit("/", 1)[-1]} - {""}


def marked(marks, path):
    """Whether the prompt behind `marks` (prompt_marks) names the file `path`, by its path or its file name, in any
    of the forms _path_forms reads. A prompt too long to mark whole counts as naming it: its middle is unread."""
    if not isinstance(marks, dict) or marks.get("cut") is True:
        return True
    names = marks.get("paths")
    if not isinstance(names, list):
        return True  # a note from before the one-file ask: nothing to tell by
    return any(_mark([f]) in names for f in _path_forms(path))


def _ids(prompt):
    """The rule ids the prompt writes as ids: `r2` as a word of its own, in lower case as the plugin shows it; or in
    backticks, or right after "rule"/"rules", in any case. A name that ends in one ("Cloudflare R2") or a word that
    holds one (`r2.dev`, `s3/r2`) is not an id (the person, 9 Dec: "only count an id that stands as an id"). The id
    of a one-use grant, right after "nsit allow", is not counted: the grant lets one call through and names no rule
    (the person, 9 Dec: "allow is not naming"); another mention of the same id still is."""
    found = {s.strip().lower() for s in _TICKED.findall(prompt) if _RULE_ID.fullmatch(s.strip().lower())}
    before = before2 = ""
    for token in prompt.replace("`", " ").split():
        word = token.strip(_EDGE)
        grant = (before2, before) == ("nsit", "allow")
        if not grant and (
            _RULE_ID.fullmatch(word) or (before in ("rule", "rules") and _RULE_ID.fullmatch(word.lower()))
        ):
            found.add(word.lower())
        before2, before = before, word.lower()
    return sorted(found)[:_MARK_TICKED]


def prompt_marks(prompt):
    """What the prompt note keeps so Stop can tell whether the person named a command, with none of the prompt's
    text: digests of every run of 1 to _MARK_WORDS words, and of each backticked span's leading runs of 2 words or
    more (`npm test` names `npm test -- --watch`, as in rule text). The digests of the rule ids it writes as ids
    (_ids) are kept apart, under `ids`, and only when there are any."""
    if not isinstance(prompt, str):
        return {"runs": [], "ticked": []}
    words = _words(prompt)
    parts = [words] if len(words) <= 2 * _MARK_END else [words[:_MARK_END], words[-_MARK_END:]]
    runs = {_mark(p[i : i + n]) for p in parts for n in range(1, _MARK_WORDS + 1) for i in range(len(p) - n + 1)}
    spans = _TICKED.findall(prompt)
    spans = spans if len(spans) <= _MARK_TICKED else spans[: _MARK_TICKED // 2] + spans[-_MARK_TICKED // 2 :]
    ticked = {_mark(_words(span)) for span in spans if len(_words(span)) >= 2}
    cut = len(words) > 2 * _MARK_END
    # digests of each word read as a file path and as its file name, for the one-file ask (marked)
    paths = set() if cut else {_mark([f]) for w in prompt.split() for f in _path_forms(w)}
    marks = {"runs": sorted(runs), "ticked": sorted(ticked), "paths": sorted(paths), "cut": cut}
    ids = _ids(prompt)
    if ids:
        marks["ids"] = sorted(_mark([i]) for i in ids)
    return marks


def prompt_names(marks, command):
    """Whether the prompt the marks came from names `command`, in any case: its words written out whole (a command
    longer than _MARK_WORDS by its first _MARK_WORDS), or its first two words or more in backticks. A rule id is
    named only when the prompt writes it as an id (_ids)."""
    if not isinstance(marks, dict) or not isinstance(command, str):
        return False
    if _RULE_ID.fullmatch(command.lower()):
        return _mark([command.lower()]) in set(marks.get("ids") or [])
    want, runs, ticked = _words(command), set(marks.get("runs") or []), set(marks.get("ticked") or [])
    if want and _mark(want[:_MARK_WORDS]) in runs:
        return True
    return any(_mark(want[:k]) in ticked for k in range(2, len(want) + 1))


def pair_for(record, text):
    """(failed, worked) for a rule Claude kept this turn, or None. The rule is a lesson only when its text names both
    a command that failed this turn and one that worked after it (_named), as "use Y, not X" does: a rule that names
    only the failed command (`run make lint before every commit`) is the person's, not a lesson. The hook's record
    decides which commands those were, never the rule's wording alone; of several, the last one named."""
    text = text if isinstance(text, str) else ""
    for f in record["failures"]:
        if f.get("settled"):
            continue
        worked = next((w for w in reversed(f["worked"]) if _named(text, w)), None)
        if worked is not None and _named(text, f["command"]):
            return f["command"], worked
    return None


def carried(record):
    """The failed commands the record took along from the last turn (load)."""
    return {f["command"] for f in record["failures"] if f.get("carried")}


def reminder(pairs, from_last=()):
    """The context line for each failure paired for the first time: Claude decides, in the tag (DECISIONS, Who
    decides what's worth keeping). A failure in `from_last` was taken along from the last turn."""
    lines = []
    for failed, worked in pairs:
        when = "in your last turn" if failed in from_last else "earlier in this turn"
        lines.append(
            f"never-say-it-twice: `{failed}` failed {when}, and `{worked}` just worked. If `{worked}` "
            f"(or another command that worked since) does the job `{failed}` was meant to do in this project, end "
            f'your final reply with <nsit add scope="*" guard="Bash({failed}*)">Use `the command that works` '
            f"to …, not `{failed}` | why: what makes `{failed}` fail here</nsit>, so the next session doesn't run it "
            "again. If they do different jobs, or it failed for a reason that won't come back (a typo, code you then "
            "fixed), add no tag. The tag only records the lesson; it doesn't change the task."
        )
    return "\n".join(lines)


def record_path(note_path):
    """The lessons record beside the session's prompt note (`<session>.json` -> `<session>.lessons.json`)."""
    return note_path[: -len(".json")] + ".lessons.json"


@contextlib.contextmanager
def locked(path):
    """One read-change-write of the record at a time: Bash calls made together can run their hooks together."""
    with store.lock(path + ".lock"):
        yield


def load(path, prompt_id):
    """This turn's record: a fresh one when there is none, or it can't be read. A record from another prompt (the
    last turn's) gives only its failures still open, and only when that turn ended with no tag (`untagged`, set by
    end_turn): not settled, and not already asked about by the Stop ask (`asked`), so nothing is asked twice. Each is
    marked `carried`, with what worked in the last turn cleared, so only a command that works in this turn pairs with
    it; a carried failure is never taken along again, so it pairs in the next turn only (the person's call, 9 Dec:
    "when a turn ends with a command that didn't run or failed and no tag, and the next turn in the same session runs
    a different command that works, keep the pair or ask once"). Every prompt rolls the record over (main), so a turn
    with no Stop still counts as the next turn."""
    try:
        with open(path, encoding="utf-8") as f:
            record = json.load(f)
    except (OSError, ValueError):
        return fresh(prompt_id)
    if not isinstance(record, dict) or not isinstance(record.get("failures"), list):
        return fresh(prompt_id)
    failures = [
        {
            "command": f["command"],
            "worked": [w for w in f["worked"] if isinstance(w, str)][-MAX_WORKED:],
            **_folders_read(f),
            **({"settled": True} if f.get("settled") is True else {}),
            **({"didnt_run": True} if f.get("didnt_run") is True else {}),
            **({"carried": True} if f.get("carried") is True else {}),
            **({"asked": True} if f.get("asked") is True else {}),
        }
        for f in record["failures"][:MAX_FAILURES]
        if isinstance(f, dict) and isinstance(f.get("command"), str) and isinstance(f.get("worked"), list)
    ]
    if record.get("prompt_id") == prompt_id:  # this turn's: its Stop's mark is kept through a save after it
        return {"prompt_id": prompt_id, "failures": failures, **({"untagged": True} if record.get("untagged") else {})}
    if record.get("untagged") is not True:
        return fresh(prompt_id)
    last = [
        {
            "command": f["command"],
            "worked": [],
            "carried": True,
            **({"in": f["in"]} if "in" in f else {}),
            **({"didnt_run": True} if f.get("didnt_run") else {}),
        }
        for f in failures
        if not (f.get("settled") or f.get("carried") or f.get("asked"))
    ]
    return {"prompt_id": prompt_id, "failures": last}


def _folders_read(f):
    """A failure's folders as the record keeps them (folder): `in`, where it failed, and `worked_in`, where each
    command that worked after it ran, for those that ran after a cd; anything else is dropped."""
    out = {}
    if isinstance(f.get("in"), str) and f["in"]:
        out["in"] = f["in"]
    ran_in = f.get("worked_in")
    if isinstance(ran_in, dict):
        kept = {w: d for w, d in ran_in.items() if w in f["worked"] and isinstance(d, str) and d}
        if kept:
            out["worked_in"] = kept
    return out


def folders(record, failed, worked):
    """The folders of a lesson's two commands, for its `lesson` entry: `failed_in` and `worked_in`, each only when
    that command ran after a cd."""
    for f in record["failures"]:
        if f["command"] == failed:
            out = {"failed_in": f["in"]} if f.get("in") else {}
            if (f.get("worked_in") or {}).get(worked):
                out["worked_in"] = f["worked_in"][worked]
            return out
    return {}


def mark_asked(record, failed):
    """The Stop ask named these failed commands: none of them is taken to the next turn (load)."""
    for f in record["failures"]:
        if f["command"] in failed:
            f["asked"] = True


def end_turn(record, untagged):
    """Stop: whether this turn ended with no tag, so its failures still open go to the next turn (load)."""
    record["untagged"] = bool(untagged)


def save(path, record):
    store.write_file(path, json.dumps(record) + "\n")
