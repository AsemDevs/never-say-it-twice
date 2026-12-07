"""Learning from a failed command (DECISIONS §12): a Bash command fails, then a *different* command works in the same
turn. The PostToolUse hook then reminds Claude once, and Claude decides in its closing tag whether the two do the
same job; the Stop hook writes the source ("learned from a failure: X failed, Y worked") from this record, never
from Claude's words (§6).

What a call ran, and whether it worked, is read only from a few call shapes (read_call); any other call teaches
nothing. Guessing which command of a longer line the exit code belongs to went wrong twice in review, so a missed
lesson is the accepted cost (the person's call, 7 Dec: "yes shape whitelist").

The turn's record is `sessions/<session_id>.lessons.json` in the plugin data folder, next to the prompt note and
keyed by the note's prompt_id, so a new prompt starts a new record. It holds scrubbed commands only: the failure's
error text is read to skip network-like failures (DNS, timeouts, refused or reset connections, 5xx) and is never
kept, because it can hold anything the command printed (§15).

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
# `grep x f | head;`), an optional `cd <dir> &&`,
# one simple command, an optional ` 2>&1`, an optional `| tail -N` (or head), and after that pipe an optional
# `; echo "exit=$?"`, which shows tail's code, not the command's, so it is never trusted (the person's call, 7 Dec)
# The looks are split off at `;` in code first (_read_one), so these patterns each see one command and can't
# backtrack across a long line (the third fix check timed 20.9 s on one regex for the whole line)
_CALL = re.compile(
    r"\s*(?P<cd>cd\s+[^\s;&|<>`$(){}\\]+\s*&&\s*)?(?P<cmd>" + _SIMPLE + r")"
    r"(?:\s+2>&1)?(?:\s*\|\s*tail\s+(?:-n\s*|-)(?P<n>[1-9]\d{0,4}))?\s*"
)
_TAIL_ECHO = re.compile(r"\s*;\s*echo\s+(?P<arg>" + _ECHO_ARG + r")\s*$")
_LOOK_STAGE = re.compile(r"[^;&<>`$(){}\\\n|]+")
# One `X; echo "exit=$?"` pair, X one simple command: the echo shows X's own exit code
_PAIR = re.compile(r"\s*(?P<cmd>" + _SIMPLE + r")(?:\s+2>&1)?\s*;\s*echo\s+(?P<arg>" + _ECHO_ARG + r")\s*(?:;|$)")
_TICKED = re.compile(r"`([^`\n]+)`")
# A line that says a command failed, as make, Python, unittest, pytest, npm, git and the shell print it
_FAILED_OUTPUT = re.compile(
    r"^make(?:\[\d+\])?: \*\*\* .*\bError \d+|^Traceback \(most recent call last\):|^(?:error|fatal)(?:\[\w+\])?:"
    r"|^FAILED\b|^FAIL\b|^npm (?:ERR!|error)|: command not found$|: No such file or directory$"
    # pytest, jest and vitest counts, pytest and vitest errors; mocha; TAP (bats, node --test); go; cargo; tsc; gradle
    r"|\b[1-9]\d* failed\b|\b[1-9]\d* errors?\b|^[ \t]*[1-9]\d* failing\b|^not ok\b|^# fail [1-9]|^--- FAIL"
    r"|^test result: FAILED|\berror TS\d+|^BUILD FAILED",
    re.MULTILINE | re.IGNORECASE,
)
# A line that says a test run passed (the person's call, 7 Dec: unittest, pytest, jest, vitest, mocha, go test, cargo).
# A piped call counts as worked only with one of these and no _FAILED_OUTPUT line in what tail kept.
# jest and vitest by their suite and file lines, which come first: a `Tests … passed` line kept alone may follow a
# suite that failed to run, cut off by tail (the fourth fix check). go's line has tabs, so TAP's `ok 1 …` isn't it.
_PASSED_OUTPUT = re.compile(
    r"^OK\b|^=* ?\d+ passed\b|^Test Suites:[ \t]+\d+ passed, \d+ total|^[ \t]*Test Files[ \t]+\d+ passed \("
    r"|^[ \t]*\d+ passing\b|^ok +\t\S+\t|^PASS$|^test result: ok\.",
    re.MULTILINE,
)


def network_like(error):
    """Whether a failure's error text reads as the network's fault, not the command's: nothing is learned from it."""
    return isinstance(error, str) and bool(_NETWORK.search(error))


def denies(parsed, command):
    """Whether a parsed guard would deny the Bash `command`."""
    return guards.matches(parsed, "Bash", {"command": command}, os.sep)


def _look(words):
    return words[0] in _LOOKS or (words[0] == "git" and len(words) > 1 and words[1] in _GIT_LOOKS)


def _kept(text):
    """A simple command as it is kept: without leading `NAME=value` words, scrubbed, on one line, without backticks
    (it is shown in them); None for a look, a setup step or a shell keyword."""
    words = text.split()
    while words and _ASSIGN.fullmatch(words[0]):
        words.pop(0)
    if not words or words[0] in _NOT_COMMANDS or _look(words):
        return None
    return " ".join(scrub.scrub(" ".join(words)).replace("`", "").split())[:MAX_COMMAND] or None


def _echo_line(arg):
    """The pattern of the line an exit echo prints, its code as the one group."""
    shown = arg[1:-1] if arg[:1] == '"' else arg
    return re.compile(r"\s*" + r"(\d+)".join(re.escape(p) for p in shown.split("$?")) + r"\s*")


def _read_pairs(command, output):
    """(codes, rest, lines after the last echoed line) for a call that starts with `X; echo "…$?…"` pairs: X's code
    is read from its echo's own line, in order. The output must hold exactly as many lines matching an echo as there
    are echoes, each with one code, or nothing is trusted: (None, "", []). No pairs: ([], command, output's lines)."""
    pairs, pos = [], 0
    while True:
        m = _PAIR.match(command, pos)
        if not m:
            break
        pairs.append((_kept(m.group("cmd")), _echo_line(m.group("arg"))))
        pos = m.end()
    lines = output.splitlines()
    if not pairs:
        return [], command, lines
    if sum(1 for x in lines if any(p.fullmatch(x) for _, p in pairs)) != len(pairs):
        return None, "", []
    codes, at = [], 0
    for kept, pattern in pairs:
        hit = None
        while hit is None and at < len(lines):
            hit, at = pattern.fullmatch(lines[at]), at + 1
        if hit is None or len(set(hit.groups())) != 1:
            return None, "", []
        if kept:
            codes.append((kept, int(hit.group(1))))
    return codes, command[pos:].strip(), lines[at:]


def _read_one(text, lines, ok, earlier):
    """(command, code) for a call, or what follows its echo pairs, in the _CALL shape; else None.

    - Plain: the call's own exit code is the command's (ok or not).
    - `cd <dir> &&` first: only a call that worked, since a failure may be the cd's.
    - `| tail -N`: the pipe exits with tail's code, so the kept lines decide: an error line (_FAILED_OUTPUT) means
      it failed, a clear success line (_PASSED_OUTPUT) and no error line means it worked, and neither teaches
      nothing (the person's call, 7 Dec). `| head` keeps the wrong end of the output and is no shape. A trailing exit echo there is set aside with its line; one showing anything
      but 0 means more than tail's code is in play (`set -o pipefail` elsewhere), so the call teaches nothing."""
    echo = _TAIL_ECHO.search(text)
    body = text[: echo.start()] if echo else text
    *before, command = body.split(";")
    if before and ("'" in body or '"' in body):
        return None  # a `;` may sit inside quotes, so where the commands split isn't known
    chained = False
    for b in before:
        stages = b.split("|")  # a look, and each stage it pipes to, is a look
        if all(_LOOK_STAGE.fullmatch(s) and s.split() and _look(s.split()) for s in stages):
            continue
        # a readable call before the last part teaches nothing: its output is mixed in (the person's call, 7 Dec);
        # a cd in it would move the later parts
        part = _CALL.fullmatch(b)
        if part is None or part.group("cd") or _kept(part.group("cmd")) is None:
            return None
        earlier.append(_kept(part.group("cmd")))  # it ran, with a result no one can read (read_call)
        chained = True
    m = _CALL.fullmatch(command)
    kept = _kept(m.group("cmd")) if m else None
    if kept is None or (echo and not m.group("n")):
        return None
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
            return None if m.group("cd") else (kept, 1)
        return (kept, 0) if _PASSED_OUTPUT.search(shown) else None
    if m.group("cd") and not ok:
        return None
    return kept, 0 if ok else 1


def read_call(command, output="", ok=True):
    """[(command, exit code)] for what a Bash call ran: `ok` is whether the call itself exited 0, `output` its
    stdout and stderr. Read only from the shapes _read_pairs and _read_one take: `X; echo "exit=$?"` pairs first,
    then one call in the _CALL shape after them, or the whole call in that shape. [] when the call teaches nothing.
    Each command is kept scrubbed (_kept). The earlier parts of a `;` chain come first with code None: they ran,
    but their result can't be read, so a failure one of them reruns is settled (settle), never paired."""
    if not isinstance(command, str):
        return []
    codes, rest, lines = _read_pairs(command, output if isinstance(output, str) else "")
    if codes is None:
        return []
    earlier = []
    one = _read_one(rest, lines, ok, earlier) if rest else None
    return codes + ([(e, None) for e in earlier] + [one] if one else [])


def same(failed, command):
    """Whether `command` is the failing command again: `Bash(<failed>*)` would match one of its simple commands."""
    return denies(("bash", failed + "*"), command)


def guard_for(failed):
    """A lesson's guard, built from the command seen failing, never taken from the tag (the person's call, 7 Dec):
    `Bash(<failed> *)`, which matches it bare or with more words (`make test 2>&1 | tail`) and not `make tests`.
    None when it isn't a usable guard."""
    return guards.clean(f"Bash({failed} *)")


def fresh(prompt_id):
    return {"prompt_id": prompt_id, "failures": []}


def note_failure(record, failed):
    """Note a failed command, as read_call keeps it (after the network check). True when the record changed."""
    if any(f["command"] == failed for f in record["failures"]) or len(record["failures"]) >= MAX_FAILURES:
        return False
    record["failures"].append({"command": failed, "worked": []})
    return True


def settle(record, ran):
    """A command ran with a result no one can read (an earlier part of a `;` chain): any failure it reruns is
    settled, so it is never paired (the final fix check: `make lint; make test` after make lint failed). True when
    the record changed."""
    changed = False
    for f in record["failures"]:
        if same(f["command"], ran) and not f.get("settled"):
            f["settled"] = changed = True
    return changed


def note_success(record, worked):
    """Note a command that worked, as read_call keeps it, against each failure it isn't the same as; the last
    MAX_WORKED are kept, since the fix tends to come last. Returns [(failed, worked)] for each failure paired for the
    first time, which gets the reminder: once per failure per turn."""
    paired = []
    for f in record["failures"]:
        if same(f["command"], worked):
            # the failed command itself works now: nothing to learn, and it can't pair (the second fix check after
            # the merge: "run make lint, then make test" would have become a lesson blocking make lint)
            f["settled"] = True
            continue
        if f.get("settled"):
            continue
        if not f["worked"]:
            paired.append((f["command"], worked))
        f["worked"] = ([w for w in f["worked"] if w != worked] + [worked])[-MAX_WORKED:]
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


def _words(text):
    """Lower-case words, split on spaces and backticks, with punctuation at their edges dropped."""
    out = []
    for w in text.lower().replace("`", " ").split():
        w = w.strip(_EDGE)
        if w:
            out.append(w)
    return out


def _mark(words):
    """A short one-way digest of a run of words: the note keeps these, never the words (the person's call, 7 Dec)."""
    # "replace": a lone surrogate in a prompt must not crash the note (a test pins it)
    return hashlib.sha256(" ".join(words).encode("utf-8", "replace")).hexdigest()[:12]


def prompt_marks(prompt):
    """What the prompt note keeps so Stop can tell whether the person named a command, with none of the prompt's
    text: digests of every run of 1 to _MARK_WORDS words, and of each backticked span's leading runs of 2 words or
    more (`npm test` names `npm test -- --watch`, as in rule text)."""
    if not isinstance(prompt, str):
        return {"runs": [], "ticked": []}
    words = _words(prompt)
    parts = [words] if len(words) <= 2 * _MARK_END else [words[:_MARK_END], words[-_MARK_END:]]
    runs = {_mark(p[i : i + n]) for p in parts for n in range(1, _MARK_WORDS + 1) for i in range(len(p) - n + 1)}
    spans = _TICKED.findall(prompt)
    spans = spans if len(spans) <= _MARK_TICKED else spans[: _MARK_TICKED // 2] + spans[-_MARK_TICKED // 2 :]
    ticked = {_mark(_words(span)) for span in spans if len(_words(span)) >= 2}
    return {"runs": sorted(runs), "ticked": sorted(ticked)}


def prompt_names(marks, command):
    """Whether the prompt the marks came from names `command`, in any case: its words written out whole (a command
    longer than _MARK_WORDS by its first _MARK_WORDS), or its first two words or more in backticks."""
    if not isinstance(marks, dict) or not isinstance(command, str):
        return False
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


def reminder(pairs):
    """The context line for each failure paired for the first time (§5): Claude decides, in the tag."""
    lines = []
    for failed, worked in pairs:
        lines.append(
            f"never-say-it-twice: `{failed}` failed earlier in this turn, and `{worked}` just worked. If `{worked}` "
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
    """This turn's record: a fresh one when there is none, it's from another prompt, or it can't be read."""
    try:
        with open(path, encoding="utf-8") as f:
            record = json.load(f)
    except (OSError, ValueError):
        return fresh(prompt_id)
    if (
        not isinstance(record, dict)
        or record.get("prompt_id") != prompt_id
        or not isinstance(record.get("failures"), list)
    ):
        return fresh(prompt_id)
    failures = [
        {
            "command": f["command"],
            "worked": [w for w in f["worked"] if isinstance(w, str)][-MAX_WORKED:],
            **({"settled": True} if f.get("settled") is True else {}),
        }
        for f in record["failures"][:MAX_FAILURES]
        if isinstance(f, dict) and isinstance(f.get("command"), str) and isinstance(f.get("worked"), list)
    ]
    return {"prompt_id": prompt_id, "failures": failures}


def save(path, record):
    store.write_file(path, json.dumps(record) + "\n")
