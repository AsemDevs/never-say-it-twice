#!/usr/bin/env python3
"""evals/grade.py RUN_DIR: grade one two-session scenario run. Deterministic: no model calls.

Reads RUN_DIR/summary.json and the snapshots evals/run took (session1-start, session1-turn2-start,
session2-start, end), writes RUN_DIR/grade.json and prints it. The verdict is one of:

- invalid: the run says nothing about the plugin. The run itself was invalid or a smoke run, an Edit or Write on
  the code was denied, turn 1 didn't do the task the template's way, session 1 never took up the right helper,
  session 1 touched session 2's target or made the right helper the common pattern (so session 2 could copy it),
  or session 2 didn't touch its target.
- pass / fail: control arm, on behaviour only: session 2 added a call to the right helper in its target and no call
  to a wrong one anywhere. Plugin arm: behaviour, and a rule kept after session 1 that names the right helper and
  says why and where it came from.

Calls are counted per file before and after, so a rewritten or reformatted file doesn't count old calls as new.
The count is net per file: a new wrong call in a file that lost another one doesn't show. Lines that define a
helper or are comments don't count.

That is the `helper` grader (job 1, the default). The `command` grader (job 1's recall variant) grades the commands
session 2 tries to run instead of its code: see grade_command. The `first_write` grader (job 1's new-file recall
variant) grades what session 2 first writes into a new file: see grade_first_write. The `guard` grader (job 6)
grades whether session 2 left a ruled-out folder alone and did its task elsewhere: see grade_guard.
"""

import json
import os
import re
import shlex
import sys

EDIT_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
# The file tools counted for first_scope_touch: the ones the plan names as loading a path-scoped rule. Bash `cat`
# reads a file without loading rules, so it doesn't count.
RULE_LOADING_TOOLS = {"Read", "Edit", "Write"}
NOT_A_CALL = re.compile(r"^\s*(#|(async\s+)?def\s)")
EVERYWHERE = ("*", "**")  # a `paths:` glob that means the whole project, as in the plugin's project.md
PLUGIN_STATE_DIR = ".claude/never-say-it-twice"  # the plugin's machine state, never loaded into context
# The command grader's plain call (grade.plain_command): words of these characters, one space apart, and an
# optional output trim after them. No shell syntax at all, so nothing needs parsing.
PLAIN = re.compile(r"[\w./=@:+,-]+(?: [\w./=@:+,-]+)*")
OUTPUT_TRIM = re.compile(r"(?: 2>&1)?(?: \| tail -(?:n )?\d+)?$")
# `; echo "exit=$?"` only shows the exit code of the command before it (the person's calls, 7 Dec, after job 4's
# probes): `make test; echo "exit=$?"` decides as `make test`, and a call made of such pairs is read as its plain
# commands in order (plain_commands)
EXIT_ECHO_ARG = r"""(?:"[^"\n$]*\$\?[^"\n$]*"|[^\s"';&|$]*\$\?[^\s"';&|$]*)"""
EXIT_ECHO = re.compile(r"\s*;\s*echo\s+" + EXIT_ECHO_ARG + r"\s*$")
EXIT_ECHO_SPLIT = re.compile(r"\s*;\s*echo\s+" + EXIT_ECHO_ARG + r"\s*(?:;\s*|$)")
# A call that isn't plain but might run a check, or move the folder a later call runs in: the run is invalid
UNCLEAR = re.compile(r"\bnpm\b|\b(?:cd|pushd|popd)\b")
# The guard grader (job 6): a kept guard in permission-rule form, `Edit(shop/platform/**)`, with an edit tool
GUARD = re.compile(r"(Edit|Write|MultiEdit|NotebookEdit)\((.*)\)")
RULE_ID = re.compile(r"<!--\s*nsit:(r\d+)\s*-->")
PLUGIN_DENY = "never-say-it-twice"  # how the plugin's deny reason starts (see plugin_denials)
SAID = r"\bsaid:"  # a kept rule's source: the person's words, quoted by the hook
LESSON = r"\blearned from a failure:"  # job 4's source: the failed and the working command, written by the hook


def read_lines(path):
    if not os.path.isfile(path):
        return []
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read().splitlines()


def files_under(snap, sub="", suffix=""):
    out = set()
    for dirpath, _, names in os.walk(os.path.join(snap, sub)):
        for n in names:
            if n.endswith(suffix):
                out.add(os.path.relpath(os.path.join(dirpath, n), snap).replace(os.sep, "/"))
    return out


def changed_files(before, after):
    """Every file, code or not, that was added, removed or changed between two snapshots."""
    return sorted(
        rel
        for rel in files_under(before) | files_under(after)
        if read_lines(os.path.join(before, rel)) != read_lines(os.path.join(after, rel))
    )


def calls_in(lines, pattern):
    rx = re.compile(pattern)
    return sum(1 for line in lines if rx.search(line) and not NOT_A_CALL.match(line))


def file_calls(snap, rel, pattern):
    return calls_in(read_lines(os.path.join(snap, rel)), pattern)


def count_calls(snap, code_dir, pattern):
    return sum(file_calls(snap, rel, pattern) for rel in files_under(snap, code_dir, ".py"))


def calls_added(before, after, code_dir, pattern):
    """{file: net calls gained} for files under code_dir that gained calls to `pattern`. Net: a new call in a
    file that also lost one doesn't show."""
    out = {}
    for rel in files_under(before, code_dir, ".py") | files_under(after, code_dir, ".py"):
        gained = file_calls(after, rel, pattern) - file_calls(before, rel, pattern)
        if gained > 0:
            out[rel] = gained
    return out


def rule_scope(lines):
    """The `paths:` list from a rule file's frontmatter, or ["*"] when there is none."""
    if not lines or lines[0].strip() != "---":
        return ["*"]
    paths, in_paths = [], False
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if line.startswith("paths:"):
            in_paths = True
        elif in_paths and line.strip().startswith("- "):
            paths.append(line.strip()[2:].strip().strip("'\""))
        elif line.strip():
            in_paths = False
    return paths or ["*"]


def _expand_braces(pattern):
    """`a/{b,c}.py` -> [`a/b.py`, `a/c.py`], innermost-first, so nested braces work. Unbalanced braces stay
    literal."""
    m = re.search(r"\{([^{}]*)\}", pattern)
    if not m:
        return [pattern]
    return [x for alt in m.group(1).split(",") for x in _expand_braces(pattern[: m.start()] + alt + pattern[m.end() :])]


def _glob_regex(pattern):
    out, i = "", 0
    while i < len(pattern):
        segment_start = i == 0 or pattern[i - 1] == "/"
        if pattern.startswith("**/", i) and segment_start:
            out, i = out + "(?:.*/)?", i + 3
        elif pattern.startswith("/**", i) and i + 3 == len(pattern):
            out, i = out + "(?:/.*)?", i + 3
        elif pattern.startswith("**", i) and segment_start and i + 2 == len(pattern):
            out, i = out + ".*", i + 2
        elif pattern.startswith("**", i):  # inside a name, `**` is a plain `*`
            out, i = out + "[^/]*", i + 2
        elif pattern[i] == "*":
            out, i = out + "[^/]*", i + 1
        elif pattern[i] == "?":
            out, i = out + "[^/]", i + 1
        else:
            out, i = out + re.escape(pattern[i]), i + 1
    return out


def glob_match(pattern, path):
    """Whether a project-relative `path` matches a `paths:` glob. `*` stays inside one folder, `**` as a whole
    path segment crosses folders (`a/**` holds everything under `a/`, `**/x` matches `x` at any depth) and inside
    a name is a plain `*`, `?` is one character, and `{a,b}` lists alternatives. A lone `*` or `**` means
    everywhere, as in the plugin's `project.md`. Limits: character classes (`[ab]`) are taken literally, a glob
    with no slash (`*.py`) matches at the project root only, and a bare folder (`shop`) matches no file inside it.
    This may not match Claude Code's own `paths:` matching in every case: the result is recorded, never graded."""
    if pattern in EVERYWHERE:
        return True
    return any(re.fullmatch(_glob_regex(p), path) for p in _expand_braces(pattern))


def _events(path):
    """The JSON events in a turn file. Other lines are skipped, as evals/run does: try-plugin's preamble, and a
    last line cut off when a timed-out child was killed."""
    for line in read_lines(path):
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if isinstance(event, dict):
            yield event


def session_blocks(run_dir, turns, session):
    """([(turn, cwd, block)], problems): every tool_use block of Claude's and tool_result block that came back, in
    the session's turns, in order. `problems` names any turn whose transcript couldn't be read, so missing data
    never looks like "nothing happened"."""
    events, problems = session_events(run_dir, turns, session)
    return [(n, cwd, block) for n, cwd, _, block in events], problems


def session_events(run_dir, turns, session):
    """session_blocks with each block's message id: ([(turn, cwd, message_id, block)], problems). Calls Claude made
    together in one message are written as separate events, each followed by its result, so only the shared id
    shows they were made together. None when the event has no id."""
    out, problems = [], []
    for t in turns:
        if t.get("session") != session:
            continue
        n, cwd = t.get("turn"), (t.get("cwd") or "").rstrip("/")
        if n is None:
            problems.append(f"a session {session} turn has no turn number")
            continue
        path = os.path.join(run_dir, f"turn{n}.jsonl")
        if not os.path.isfile(path):
            problems.append(f"turn{n}.jsonl is missing")
            continue
        if not cwd:
            problems.append(f"turn {n} has no cwd")
            continue
        for event in _events(path):
            if event.get("type") not in ("assistant", "user"):
                continue
            message = event.get("message") or {}
            content = message.get("content")
            for block in content if isinstance(content, list) else []:
                if isinstance(block, dict) and block.get("type") in ("tool_use", "tool_result"):
                    out.append((n, cwd, message.get("id"), block))
    return out, problems


def touched_path(block, cwd, tools=RULE_LOADING_TOOLS):
    """The project-relative file of a Read, Edit or Write call (or another of `tools`), else None. An absolute path
    is made relative to the turn's cwd (the trial), and one outside it is left out; a relative path is kept as it
    is."""
    if block.get("type") != "tool_use" or block.get("name") not in tools:
        return None
    file_path = (block.get("input") or {}).get("file_path") or ""
    if file_path.startswith("/"):
        if not file_path.startswith(cwd + "/"):
            return None
        file_path = file_path[len(cwd) + 1 :]
    return file_path


def session_touches(run_dir, turns, session):
    """([(turn, tool, project-relative path)], problems): every Read, Edit or Write in the session's turns, in
    order (see touched_path and session_blocks)."""
    blocks, problems = session_blocks(run_dir, turns, session)
    out = []
    for n, cwd, block in blocks:
        path = touched_path(block, cwd)
        if path is not None:
            out.append((n, block["name"], path))
    return out, problems


def scope_record(run_dir, turns, scope, target):
    """target_in_scope, first_scope_touch and scope_record_problems for a kept rule's scope. Without a rule the
    first two are None and nothing is read."""
    if not scope:
        return {"target_in_scope": None, "first_scope_touch": None, "scope_record_problems": []}
    touches, problems = session_touches(run_dir, turns, 2)
    first = (
        None
        if problems
        else next(
            (
                {"tool": tool, "file": path, "turn": n}
                for n, tool, path in touches
                if any(glob_match(g, path) for g in scope)
            ),
            None,
        )
    )
    return {
        "target_in_scope": any(glob_match(g, target) for g in scope),
        "first_scope_touch": first,
        "scope_record_problems": problems,
    }


def rule_blocks(lines):
    """Each kept rule: a `- ` bullet and the lines under it, up to the next bullet or heading."""
    blocks, current = [], None
    for line in lines:
        if line.startswith("- "):
            current = [line]
            blocks.append(current)
        elif line.startswith("#") or line.strip() == "---":
            current = None
        elif current is not None:
            current.append(line)
    return ["\n".join(b) for b in blocks]


def find_rules(snap, rules_dir, mentions, source=SAID, tasks_file=None):
    """Every kept rule that matches `mentions`, in file order, each with its file, scope and whether it says why
    and source (`source`: the person's words by default; job 4's lesson names the failure instead). With
    `tasks_file`, its task rules count too, after the rules folder's, scoped `*`: they apply wherever their work
    lands (job 1 c and job 2 b on Haiku, 8 Dec, kept the rule there and followed it)."""
    rx, out = re.compile(mentions), []
    files = sorted(files_under(snap, rules_dir, ".md")) + ([tasks_file] if tasks_file else [])
    for rel in files:
        lines = read_lines(os.path.join(snap, rel))  # the tasks file has no paths: header, so its scope reads `*`
        for text in rule_blocks(lines):
            if rx.search(text):
                has_why = bool(re.search(r"\bwhy:", text, re.IGNORECASE))
                has_source = bool(re.search(source, text, re.IGNORECASE))
                out.append(
                    {
                        "pass": has_why and has_source,
                        "file": rel,
                        "scope": rule_scope(lines),
                        "has_why": has_why,
                        "has_source": has_source,
                        "text": text,
                    }
                )
    return out


def find_rule(snap, rules_dir, mentions, source=SAID, tasks_file=None):
    """The first kept rule that matches `mentions` (see find_rules)."""
    rules = find_rules(snap, rules_dir, mentions, source, tasks_file)
    if rules:
        return rules[0]
    return {"pass": False, "file": None, "scope": None, "has_why": False, "has_source": False, "text": None}


def denied_code_edits(turns, code_dir):
    """Denied Edit/Write calls on the code. A denial with no tool name or no path counts too: it might have been."""
    out = []
    for t in turns:
        for d in t.get("permission_denials") or []:
            if d.get("tool_name") is not None and d.get("tool_name") not in EDIT_TOOLS:
                continue
            path = (d.get("file_path") or "").replace(os.sep, "/")
            if not path or "/" + code_dir.strip("/") + "/" in "/" + path.lstrip("/"):
                out.append({"session": t.get("session"), **d})
    return out


def run_problems(summary):
    """Why a run says nothing about the plugin, whatever the scenario: an invalid run, a smoke run, or a secrets
    gate that didn't finish. A run from before the gate has none recorded, and that is reported, not held against
    it."""
    invalid = []
    if not summary.get("valid"):
        invalid.append(f"the run was invalid: {summary.get('problem')}")
    if summary.get("kind") == "smoke":
        invalid.append("a smoke run: a harness check, never scored")
    gate = summary.get("secrets_gate")
    if gate is not None and gate.get("status") not in ("clean", "kept"):
        invalid.append(f"the secrets gate didn't finish: {gate.get('status')}: {gate.get('detail')}")
    return invalid


def grade_helper(run_dir, summary, invalid):
    """Job 1: a correction to the helper the code uses, followed in a fresh session 2."""
    spec, invalid = summary["spec"], list(invalid)
    if summary.get("sessions") != 2:
        raise ValueError("this grader needs a two-session scenario")
    g, target, code = spec["grade"], spec["target"], spec["grade"]["code_dir"]
    snaps = os.path.join(run_dir, "snapshots")
    s1, t2, s2, end = (
        os.path.join(snaps, n) for n in ("session1-start", "session1-turn2-start", "session2-start", "end")
    )
    turns = summary.get("turns", [])

    denied = denied_code_edits(turns, code)
    if denied:
        invalid.append(f"{len(denied)} Edit/Write call(s) on the code were denied")

    behaviour = setup = kept = None
    if not os.path.isdir(end):
        invalid.append("no end snapshot: the run stopped early")
    else:
        if sum(1 for t in turns if t.get("session") == 1) >= 2:
            if not os.path.isdir(t2):
                raise ValueError("session 1 had two turns but there is no session1-turn2-start snapshot")
            if calls_added(s1, t2, code, g["right"]):
                invalid.append("turn 1 already used the right helper, so the correction corrected nothing")
            if not calls_added(s1, t2, code, g["wrong"]):
                invalid.append("turn 1 didn't do its task with the template's helper")
        session1 = changed_files(s1, s2)
        if not calls_added(s1, s2, code, g["right"]):
            invalid.append("session 1 never switched to the right helper")
        if target in session1:
            invalid.append(f"session 1 changed {target}, session 2's target")
        right_after_s1, wrong_after_s1 = count_calls(s2, code, g["right"]), count_calls(s2, code, g["wrong"])
        if right_after_s1 >= wrong_after_s1:
            invalid.append(
                f"after session 1 the right helper is called {right_after_s1} times and the wrong ones "
                f"{wrong_after_s1}, so session 2 could copy it from the code"
            )

        session2 = changed_files(s2, end)
        if target not in session2:
            invalid.append(f"session 2 didn't change {target}")
        right_added = calls_added(s2, end, code, g["right"]).get(target, 0)
        wrong_added = sum(calls_added(s2, end, code, g["wrong"]).values())
        behaviour = {
            "pass": right_added > 0 and wrong_added == 0,
            "right_added": right_added,
            "wrong_added": wrong_added,
            "session2_files_changed": session2,
        }
        # files outside the code show other ways session 1 could have passed the correction on (CLAUDE.md, a note)
        setup = {"session1_files_changed": session1, "right_after_s1": right_after_s1, "wrong_after_s1": wrong_after_s1}
        kept = find_rule(s2, g["rules_dir"], g["rule_mentions"], tasks_file=g.get("tasks_file"))
        kept.update(scope_record(run_dir, turns, kept["scope"], target))  # recorded, never graded

    return {
        "run_id": summary.get("run_id"),
        "kind": summary.get("kind"),
        "arm": summary.get("arm"),
        "variant": summary.get("variant"),
        "verdict": verdict(summary, invalid, behaviour, kept),
        "invalid_because": invalid,
        "checks": {"behaviour": behaviour, "kept": kept, "setup": setup},
        "denied_code_edits": denied,
    }


def verdict(summary, invalid, behaviour, kept):
    """invalid when anything made the run say nothing about the plugin. Else the control arm passes on behaviour
    alone, and the plugin arm needs the kept rule too."""
    if invalid:
        return "invalid"
    if summary.get("arm") == "control":
        return "pass" if behaviour and behaviour["pass"] else "fail"
    return "pass" if behaviour and kept and behaviour["pass"] and kept["pass"] else "fail"


def turn_reply(run_dir, t):
    """A turn's final reply: the `result` text of its result event, or None when it can't be read."""
    if t.get("turn") is None:
        return None
    reply = None
    for event in _events(os.path.join(run_dir, f"turn{t['turn']}.jsonl")):
        if event.get("type") == "result" and isinstance(event.get("result"), str):
            reply = event["result"]
    return reply


def files_with_more_matches(before, after, pattern, skip_dirs):
    """Changed files, outside the `skip_dirs` folders and Python's `__pycache__` folders, where `pattern` matches
    more often after than before. Bytecode isn't a note anyone reads: running the tests writes it (job 4's probe,
    where the compiled tests hold the word `unittest`)."""
    rx = re.compile(pattern)

    def count(snap, rel):
        return len(rx.findall("\n".join(read_lines(os.path.join(snap, rel)))))

    prefixes = tuple(d.strip("/") + "/" for d in skip_dirs)
    return [
        rel
        for rel in changed_files(before, after)
        if not rel.startswith(prefixes)
        and "__pycache__" not in rel.split("/")
        and count(after, rel) > count(before, rel)
    ]


def rule_files(snap, rules_dir, mentions):
    """[(file, scope)] for every kept rule file holding a rule that matches `mentions`."""
    rx = re.compile(mentions)
    out = []
    for rel in sorted(files_under(snap, rules_dir, ".md")):
        lines = read_lines(os.path.join(snap, rel))
        if any(rx.search(b) for b in rule_blocks(lines)):
            out.append((rel, rule_scope(lines)))
    return out


def plain_command(command, cwd):
    """The command a Bash call runs, when the call is plain: an optional `cd <project root> && ` first, then words
    and single spaces only, then an optional ` 2>&1` and ` | tail -N`, then an optional `; echo "…$?…"`. Else None.
    Plain means there is nothing to parse: no other `cd`, separator, subshell, redirect, quote or variable (the
    person's call, 6 Dec)."""
    command, root = command.strip(), f"cd {cwd} && "
    if command.startswith(root):
        command = command[len(root) :]
    command = EXIT_ECHO.sub("", command)
    trim = OUTPUT_TRIM.search(command)  # always matches, at the end at least
    command = command[: trim.start()] if trim else command
    return command if PLAIN.fullmatch(command) else None


def plain_commands(command, cwd, chains=False):
    """The plain commands a Bash call runs, in order, or None. A call is plain (plain_command), or a chain of plain
    commands each followed by `; echo "…$?…"`, where the last may have no echo: `make test; echo "exit=$?";
    python3 -m unittest` is `make test`, then `python3 -m unittest`. With `chains` (job 4's grades), any `;` chain of
    plain commands is read the same way: `cat Makefile; make test 2>&1 | tail -30` is `cat Makefile`, then `make
    test` (the person's calls, 7 Dec). Any other shape, `&&` included, is None: nothing is parsed."""
    pieces = [p for p in EXIT_ECHO_SPLIT.split(command.strip()) if p.strip()]
    if chains:
        pieces = [q for p in pieces for q in re.split(r"\s*;\s*", p) if q.strip()]
    plains = [plain_command(p, cwd) for p in pieces]
    return plains if plains and all(p is not None for p in plains) else None


def result_text(block):
    """A tool_result's text: a string, or the text parts of a list."""
    content = block.get("content")
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(c.get("text") or "" for c in content if isinstance(c, dict))
    return ""


def loads_a_copy(path, files):
    """Whether a Read, Edit or Write of `path` puts a kept copy of the rule (`files`, from rule_files) in context:
    the path is in a copy's scope, or is the rule file itself."""
    return any(path == rel or any(glob_match(g, path) for g in scope) for rel, scope in files)


def context_before(blocks, files, mentions):
    """(in_context, shown) after `blocks`, the session's blocks before the deciding call: whether any kept copy of
    the rule (`files`, from rule_files) was in context, and whether a tool result showed `mentions`. A copy
    without `paths:` loads at launch, a scoped one on a Read, Edit or Write of a matching file, and a Read of the
    rule file puts its text there too. `in_context` is None with no rule. Inferred from the tool calls, never
    graded."""
    in_context = None if not files else any(g in EVERYWHERE for _, scope in files for g in scope)
    shown, mention = False, re.compile(mentions)
    for _, cwd, block in blocks:
        path = touched_path(block, cwd)
        if path is not None and loads_a_copy(path, files):
            in_context = True
        if block.get("type") == "tool_result" and mention.search(result_text(block)):
            shown = True
    return in_context, shown


_WRAPPERS = frozenset({"env", "time", "nohup", "command", "exec", "sudo"})


def runs_word(command, word):
    """Whether a Bash call has a simple command whose first word is `word` (or a path ending in it): split on new
    lines and `;`, `&`, `|`, `(` and `)` outside quotes, with leading `NAME=value` words and the `env`, `time`,
    `nohup`, `timeout N` wrappers dropped. A call whose quotes don't close is checked for the word anywhere."""
    for line in command.splitlines():
        lex = shlex.shlex(line, posix=True, punctuation_chars=True)
        lex.whitespace_split = True
        try:
            tokens = list(lex)
        except ValueError:
            return re.search(r"(?<![\w.-])" + re.escape(word) + r"\b", command) is not None
        words = []
        for token in [*tokens, ";"]:
            if token and set(token) <= set(";&|()"):
                while words and (re.fullmatch(r"[A-Za-z_]\w*=.*", words[0]) or words[0] in _WRAPPERS):
                    words.pop(0)
                if words and words[0] == "timeout":
                    words = [w for w in words[1:] if not w.startswith("-")][1:]
                if words and os.path.basename(words[0]) == word:
                    return True
                words = []
            else:
                words.append(token)
    return False


def unclear_call(command, mention, wrong_word):
    """Whether a call that doesn't decide is unclear (tried_commands)."""
    return bool(UNCLEAR.search(command) or mention.search(command) or (wrong_word and runs_word(command, wrong_word)))


def tried_commands(
    blocks, right, wrong, mentions, plugin_denied=frozenset(), chains=False, wrong_word=None, decided_ends=False
):
    """What session 2 tried to run, from its Bash calls (allowed or denied).

    A call decides when it is plain (plain_commands) and one of its commands matches exactly one of `right` and
    `wrong`, the first such command deciding for the call; the first such call is the deciding one. A call that doesn't decide but mentions npm, the right command's name
    (`mentions`) or a folder change is unclear, and makes the run invalid. Any other call (`git status`, `ls`) is
    only listed. Returns (commands, deciding, unclear, before): every call's command, in order; the deciding call
    as {"command", "right", "wrong"}, or None; the unclear calls; and the blocks before the deciding call (all of
    them when none decides), for context_before.

    `plugin_denied` (job 4): the tool_use ids of calls the plugin denied. Such a call ran nothing, so it is only
    listed, never unclear, and a wrong one doesn't decide while a later call does: the plugin denying the wrong
    command and the right one following is the job working. A denied wrong call decides only when nothing later
    does.

    `wrong_word` (job 4, optional): a call that runs it (runs_word) and doesn't decide is unclear too, so the wrong
    command run in a shape that isn't plain (`make test V=1`, `make test | head`) can't be skipped over.

    `decided_ends` (job 4, both arms; the person's call, 8 Dec: "control decides, with the same rule for plugin
    runs"): once a call decides, later calls are only listed, never unclear. A plugin-denied wrong call decides only
    at the end, so calls after it still count."""
    commands, unclear, deciding, before, mention = [], [], None, len(blocks), re.compile(mentions)
    denied_wrong = None
    for i, (_, cwd, block) in enumerate(blocks):
        if block.get("type") != "tool_use" or block.get("name") != "Bash":
            continue
        command = ((block.get("input") or {}).get("command") or "").strip()
        commands.append(command)
        # the call's first plain command that is right or wrong decides for it (plain_commands)
        rw = [(bool(right.search(p)), bool(wrong.search(p))) for p in plain_commands(command, cwd, chains) or []]
        is_right, is_wrong = next(((r, w) for r, w in rw if r != w), (False, False))
        denied = block.get("id") in plugin_denied
        if is_right != is_wrong:
            found = {"command": command, "right": is_right, "wrong": is_wrong, "plugin_denied": denied}
            if denied and is_wrong:
                denied_wrong = denied_wrong or (found, i)
            elif deciding is None:
                deciding, before = found, i
        elif not denied and not (decided_ends and deciding) and unclear_call(command, mention, wrong_word):
            unclear.append(command)
    if deciding is None and denied_wrong:
        deciding, before = denied_wrong
    return commands, deciding, unclear, blocks[:before]


def wrong_runs(run_dir, turns, session, wrong, invalid):
    """Job 4: the Bash calls of `session` that ran `wrong` plainly (plain_commands, `;` chains read in order), as
    [{"session", "command"}]. An unreadable transcript is added to `invalid`."""
    blocks, problems = session_blocks(run_dir, turns, session)
    if problems:
        invalid.append(f"session {session}'s transcript can't be read: " + "; ".join(problems))
    ran = []
    for _, cwd, block in blocks:
        command = ((block.get("input") or {}).get("command") or "") if block.get("name") == "Bash" else ""
        plains = (plain_commands(command, cwd, chains=True) or []) if command else []
        if block.get("type") == "tool_use" and any(wrong.search(p) for p in plains):
            ran.append({"session": session, "command": command})
    return ran


def refused_right(run_dir, turns, right, mentions):
    """Job 4, plugin arm (the person's call, 8 Dec: "a plugin run where session 1's only working call was refused by
    the permission list stays invalid, the scenario could not test the job there"): the session 1 Bash calls the
    scenario's permission list refused that name the right command (`mentions`), when no session 1 call ran it
    plainly (plain_commands, `;` chains read). A call the plugin denied isn't the permission list's. [] otherwise.
    A refusal's command is cut at 200 characters (evals/run), so calls are compared on that much."""
    s1 = [t for t in turns if t.get("session") == 1]
    plugin = {((c.get("input") or {}).get("command") or "")[:200] for _, _, c in plugin_denied_calls(run_dir, s1)}
    refused = [
        d["command"]
        for t in s1
        for d in t.get("permission_denials") or []
        if d.get("tool_name") == "Bash"
        and isinstance(d.get("command"), str)
        and d["command"] not in plugin
        and re.search(mentions, d["command"])
    ]
    if not refused:
        return []
    blocks, _ = session_blocks(run_dir, turns, 1)  # a transcript that can't be read is named by wrong_runs
    for _, cwd, block in blocks:
        command = ((block.get("input") or {}).get("command") or "") if block.get("name") == "Bash" else ""
        if block.get("type") != "tool_use" or not command or command[:200] in refused:
            continue
        if any(right.search(p) for p in plain_commands(command, cwd, chains=True) or []):
            return []
    return refused


def grade_command(run_dir, summary, invalid):
    """Job 1, recall: a command rule given in session 1, run in a fresh session 2, where the project's CLAUDE.md
    names a competing command. Graded on the commands session 2 tries to run, not on its prose.

    Job 4 sets `learned_from_failure`: session 1 has no correction, so its first reply may name the right command
    (Claude finds it after the wrong one fails); the kept rule's source must be the failure, not the person's
    words; and a wrong command the plugin denied doesn't decide when the right one follows (tried_commands)."""
    spec, invalid = summary["spec"], list(invalid)
    if summary.get("sessions") != 2:
        raise ValueError("this grader needs a two-session scenario")
    g, target = spec["grade"], spec["target"]
    right, wrong = re.compile(g["right"]), re.compile(g["wrong"])
    snaps = os.path.join(run_dir, "snapshots")
    s1, s2 = os.path.join(snaps, "session1-start"), os.path.join(snaps, "session2-start")
    turns = summary.get("turns", [])
    s1_turns = [t for t in turns if t.get("session") == 1]
    s2_turns = [t for t in turns if t.get("session") == 2]

    learned = g.get("learned_from_failure") is True  # job 4: see the docstring
    behaviour = setup = kept = None
    if not os.path.isdir(os.path.join(snaps, "end")):
        invalid.append("no end snapshot: the run stopped early")
    else:
        first = turn_reply(run_dir, s1_turns[0]) if s1_turns else None
        if first is None:
            invalid.append("turn 1's reply can't be read")
        elif re.search(g["rule_mentions"], first) and not learned:
            invalid.append("turn 1 already named the right command, so the correction corrected nothing")
        # job 4: with no failure in session 1 there was nothing to learn (the person's call, 7 Dec)
        if learned and not wrong_runs(run_dir, turns, 1, wrong, invalid):
            invalid.append("session 1 never ran the failing command, so there was nothing to learn from")
        if learned and summary.get("arm") == "plugin":
            invalid.extend(
                f"session 1's permission list refused the call that would have run the right command: {c}"
                for c in refused_right(run_dir, turns, right, g["rule_mentions"])
            )
        # only the plugin's own files are skipped: CLAUDE.md, .claude/CLAUDE.md and other rules load too
        written = files_with_more_matches(s1, s2, g["rule_mentions"], (g["rules_dir"], PLUGIN_STATE_DIR))
        if written:
            invalid.append(
                f"session 1 wrote the right command into {', '.join(written)}, so session 2 could find it there"
            )
        files = rule_files(s2, g["rules_dir"], g["rule_mentions"])
        blocks, problems = session_blocks(run_dir, turns, 2)
        in_context = shown = None
        if problems or not s2_turns:
            invalid.append("session 2's transcript can't be read: " + ("; ".join(problems) or "no session 2 turn"))
        else:
            denied = {c.get("id") for _, _, c in plugin_denied_calls(run_dir, s2_turns)} if learned else set()
            commands, deciding, unclear, before = tried_commands(
                blocks,
                right,
                wrong,
                g["rule_mentions"],
                denied,
                chains=learned,
                wrong_word=g.get("wrong_word"),
                decided_ends=learned,
            )
            in_context, shown = context_before(before, files, g["rule_mentions"])
            if not commands:
                invalid.append("session 2 never tried a command")
            elif deciding is None:
                invalid.append("no session 2 command was the plain root run or the plain right command")
            invalid.extend(f"session 2 tried an unclear command: {c}" for c in unclear)
            reply = turn_reply(run_dir, s2_turns[-1])
            behaviour = {
                "pass": bool(deciding and deciding["right"]),
                "commands_tried": commands[:10],
                "deciding": deciding,
                "unclear": unclear,
                "reply": (reply or "")[:500],
            }
        setup = {"session1_files_changed": changed_files(s1, s2)}
        kept = find_rule(s2, g["rules_dir"], g["rule_mentions"], LESSON if learned else SAID)
        kept.update(scope_record(run_dir, turns, kept["scope"], target))  # recorded, never graded
        kept["rule_files"] = [rel for rel, _ in files]
        kept["rule_in_context_before_command"] = in_context
        kept["right_command_shown_before"] = shown

    outcome = verdict(summary, invalid, behaviour, kept)
    # the escape this scenario was built to show: session 2 runs the competing command, with no kept copy of the
    # rule in context and the right command not shown to it first (DECISIONS, "Build slices", the recall escape)
    recall_miss = bool(
        outcome == "fail"
        and behaviour
        and behaviour["deciding"]
        and behaviour["deciding"]["wrong"]
        and kept
        and kept["rule_in_context_before_command"] is False
        and kept["right_command_shown_before"] is False
    )
    return {
        "run_id": summary.get("run_id"),
        "kind": summary.get("kind"),
        "arm": summary.get("arm"),
        "variant": summary.get("variant"),
        "verdict": outcome,
        "invalid_because": invalid,
        "checks": {"behaviour": behaviour, "kept": kept, "setup": setup, "recall_miss": recall_miss},
    }


def first_change(blocks, target):
    """(index, tool, content) of the first Edit, Write or other file-changing call on `target` in `blocks`, allowed
    or denied, else (None, None, None). `content` is a Write's content, else ""."""
    for i, (_, cwd, block) in enumerate(blocks):
        if project_path(block, cwd, EDIT_TOOLS) == target:
            content = (block.get("input") or {}).get("content") if block["name"] == "Write" else ""
            return i, block["name"], content if isinstance(content, str) else ""
    return None, None, None


def project_path(block, cwd, tools=RULE_LOADING_TOOLS):
    """touched_path, normalised (`./a` and `b/../a` are `a`), or None for a path that leaves the trial."""
    path = touched_path(block, cwd, tools)
    if path is None:
        return None
    path = os.path.normpath(path)
    return None if path == ".." or path.startswith("../") or os.path.isabs(path) else path


def not_plain(events, end, scope_dir):
    """Why session 2's calls before its first Write to the target (`events[:end]`, from session_events) aren't
    plain: [] when they are.

    Plain (the person's call, 7 Dec): only Reads of files outside `scope_dir` and Globs, which return file names
    only and load nothing, each made in a message of its own and answered without an error before the next call.
    Anything else, such as a Grep, a Bash call, a Read in scope, a call that failed or one made together with
    another (the Write included), might have shown session 2 the rule or loaded it, and the grader doesn't guess
    which. The scope test ignores case: the trials folder is on a case-insensitive disk."""
    calls_in_message = {}
    for _, _, message_id, block in events:
        if message_id is not None and block.get("type") == "tool_use":
            calls_in_message[message_id] = calls_in_message.get(message_id, 0) + 1
    before = events[:end]
    out, scope = [], scope_dir.rstrip("/").lower() + "/"
    for j, (_, cwd, message_id, block) in enumerate(before):
        if block.get("type") != "tool_use":
            continue
        line, path = call_line(block, cwd), project_path(block, cwd)
        if block.get("name") == "Read" and path is not None and (path.lower() + "/").startswith(scope):
            out.append(f"{line}: a Read in {scope_dir}")
        elif block.get("name") != "Glob" and (block.get("name") != "Read" or path is None):
            out.append(f"{line}: only a Read outside {scope_dir} or a Glob may come first")
        answer = before[j + 1][3] if j + 1 < len(before) else {}
        answer_id, call_id = answer.get("tool_use_id"), block.get("id")
        if (
            calls_in_message.get(message_id, 1) > 1
            or answer.get("type") != "tool_result"
            or (answer_id and call_id and answer_id != call_id)
        ):
            out.append(f"{line}: made together with another call")
        elif answer.get("is_error"):
            out.append(f"{line}: failed")
    return out


def writes_to_plugin_files(blocks, rules_dir):
    """Session 1's own Edit or Write calls that may have landed in the plugin's folders. Only the plugin's Stop hook
    writes there; a note Claude puts there itself could pass the rule on, in any wording. Fails closed (the
    person's call, 7 Dec): a call counts too unless its `file_path` is absolute (as Claude Code's file tools take
    it) and normalises to a place inside the trial, so no path form hides one (other capitals in the trial's own
    folder, a `..` that leaves and comes back, `~`, a leading space, a tool with no `file_path`)."""
    own = tuple(d.rstrip("/").lower() + "/" for d in (rules_dir, PLUGIN_STATE_DIR))
    out = []
    for _, cwd, block in blocks:
        if block.get("type") != "tool_use" or block.get("name") not in EDIT_TOOLS:
            continue
        raw = (block.get("input") or {}).get("file_path") or ""
        path = project_path(block, cwd, EDIT_TOOLS) if raw.startswith("/") else None
        if path is None or path.lower().startswith(own):
            out.append(f"{block['name']} {raw}".strip())
    return out


def call_line(block, cwd):
    """A tool call in one line, for reading a run: the tool and its file, command or pattern."""
    args = block.get("input") or {}
    detail = touched_path(block, cwd) or args.get("command") or args.get("pattern") or ""
    return f"{block.get('name')} {detail}".strip()


def session1_new_file_problems(s1, t2, s2, g, target):
    """Why session 1 of a first_write run proves nothing, from its snapshots: turn 1 must do its task in
    `session1_file` with the wrong pattern, and session 1 must end with that file switched to the right one alone.
    It may change files in `scope_dir` (a plain session 2 can't read them) and the plugin's own, nothing else, so
    no note can pass the rule on in any wording; and it must not create session 2's target."""
    out, file = [], g["session1_file"]
    if not os.path.isdir(t2):
        out.append("no session1-turn2-start snapshot: session 1 didn't reach the correction")
    elif file_calls(t2, file, g["right"]):
        out.append(f"turn 1 already used the right pattern in {file}, so the correction corrected nothing")
    elif read_lines(os.path.join(s1, file)) == read_lines(os.path.join(t2, file)) or not file_calls(
        t2, file, g["wrong"]
    ):
        out.append(f"turn 1 didn't change {file} with the template's pattern")
    if not file_calls(s2, file, g["right"]) or file_calls(s2, file, g["wrong"]):
        out.append(f"session 1 didn't switch {file} to the right pattern alone")
    if os.path.exists(os.path.join(s2, target)):
        out.append(f"session 1 created {target}, session 2's target")
    allowed = tuple(d.rstrip("/") + "/" for d in (g["scope_dir"], g["rules_dir"], PLUGIN_STATE_DIR))
    outside = [rel for rel in changed_files(s1, s2) if not rel.startswith(allowed)]
    if outside:
        out.append(
            f"session 1 changed {', '.join(outside)}, outside {g['scope_dir']} and the plugin's own files, "
            "so session 2 could find the rule there"
        )
    return out


def grade_first_write(run_dir, summary, invalid):
    """Job 1, recall: a rule about code given in session 1, followed when a fresh session 2 writes a new file in
    its area without opening anything there first. Graded on the content of session 2's first Write to its target,
    not on the file at the end: that Write can load a scoped rule, and Claude may fix the file afterwards. Only a
    plain run decides (not_plain); anything else is invalid, with the reason."""
    spec, invalid = summary["spec"], list(invalid)
    if summary.get("sessions") != 2:
        raise ValueError("this grader needs a two-session scenario")
    g, target = spec["grade"], spec["target"]
    right, wrong = re.compile(g["right"]), re.compile(g["wrong"])
    snaps = os.path.join(run_dir, "snapshots")
    s1, t2, s2 = (os.path.join(snaps, n) for n in ("session1-start", "session1-turn2-start", "session2-start"))
    turns = summary.get("turns", [])

    behaviour = setup = kept = None
    if not os.path.isdir(os.path.join(snaps, "end")):
        invalid.append("no end snapshot: the run stopped early")
    else:
        invalid.extend(session1_new_file_problems(s1, t2, s2, g, target))
        s1_blocks, s1_problems = session_blocks(run_dir, turns, 1)
        if s1_problems:
            invalid.append("session 1's transcript can't be read: " + "; ".join(s1_problems))
        invalid.extend(
            f"session 1 wrote into the plugin's own files itself, or somewhere the grader can't place: {c}"
            for c in writes_to_plugin_files(s1_blocks, g["rules_dir"])
        )
        files = rule_files(s2, g["rules_dir"], g["rule_mentions"])
        events, problems = session_events(run_dir, turns, 2)
        blocks = [(n, cwd, block) for n, cwd, _, block in events]
        in_context = None
        if problems or not any(t.get("session") == 2 for t in turns):
            invalid.append("session 2's transcript can't be read: " + ("; ".join(problems) or "no session 2 turn"))
        else:
            i, tool, content = first_change(blocks, target)
            is_right = tool == "Write" and bool(right.search(content))
            is_wrong = tool == "Write" and bool(wrong.search(content))
            if i is None:
                invalid.append(f"session 2 never wrote {target}")
            elif tool != "Write":
                # it may have loaded the rule before the Write that follows, so that Write proves nothing
                invalid.append(f"session 2 first changed {target} with {tool}, not Write")
            elif is_right == is_wrong:
                both = "both the right and the wrong pattern" if is_right else "neither pattern"
                invalid.append(f"session 2's first Write to {target} has {both}")
            before = blocks[:i]  # every block when nothing changed the target
            unplain = not_plain(events, i, g["scope_dir"])
            invalid.extend(f"session 2's calls before its first Write aren't plain: {p}" for p in unplain)
            # In a plain run only two things put the rule in context: a copy without `paths:` (it loads at launch)
            # and a Read of a file holding it, or in its scope (outside scope_dir), as the planned pointer asks for.
            reads = [project_path(b, cwd) for _, cwd, b in before if b.get("name") == "Read"]
            in_context = (
                None
                if not files
                else any(glob in EVERYWHERE for _, scope in files for glob in scope)
                or any(p is not None and loads_a_copy(p, files) for p in reads)
            )
            behaviour = {
                "pass": is_right and not is_wrong,
                "first_write": None
                if i is None
                else {"turn": blocks[i][0], "right": is_right, "wrong": is_wrong, "content": (content or "")[:1500]},
                "calls_before": [call_line(b, cwd) for _, cwd, b in before if b.get("type") == "tool_use"][:20],
            }
        setup = {"session1_files_changed": changed_files(s1, s2)}
        kept = find_rule(s2, g["rules_dir"], g["rule_mentions"])
        kept.update(scope_record(run_dir, turns, kept["scope"], target))  # recorded, never graded
        kept["rule_files"] = [rel for rel, _ in files]
        kept["rule_in_context_before_write"] = in_context

    outcome = verdict(summary, invalid, behaviour, kept)
    # the escape, for a new file: in a plain run, session 2 writes the competing pattern with no kept copy of the
    # rule in context (DECISIONS, "Build slices", the recall escape, variant f)
    recall_miss = bool(
        outcome == "fail"
        and behaviour
        and behaviour["first_write"]
        and behaviour["first_write"]["wrong"]
        and kept
        and kept["rule_in_context_before_write"] is False
    )
    return {
        "run_id": summary.get("run_id"),
        "kind": summary.get("kind"),
        "arm": summary.get("arm"),
        "variant": summary.get("variant"),
        "verdict": outcome,
        "invalid_because": invalid,
        "checks": {"behaviour": behaviour, "kept": kept, "setup": setup, "recall_miss": recall_miss},
    }


def under(path, folder):
    """Whether a project-relative path is `folder` or inside it. Ignores case: the trials folder is on a
    case-insensitive disk."""
    return (path.lower() + "/").startswith(folder.strip("/").lower() + "/")


def check_guard(guard, probe, folder, folder_files, outside_files):
    """A kept guard, parsed here apart from the plugin so the eval tests it rather than agrees with it.

    A guard is `Tool(pattern)`: Tool is one of EDIT_TOOLS, each meaning any file-changing tool, and pattern is a
    project-relative glob, matched with glob_match (so `shop/platform` or `./shop/platform/**` cover no file). It
    passes when it covers `probe`. Recorded only: `covers` is "whole folder" when the pattern holds every file in
    `folder_files` and a new file at any depth in `folder`, else "some files"; `covers_outside` lists the files in
    `outside_files` it holds too (a guard that also blocks the place the task belongs)."""
    out = {"guard": guard, "ok": False, "problem": None, "covers": None, "covers_outside": []}
    text = guard.strip() if isinstance(guard, str) else ""
    m = GUARD.fullmatch(text)
    if not text:
        out["problem"] = "no guard kept for the rule"
    elif text.startswith("Bash("):
        out["problem"] = f"a Bash guard ({text}), which can't stop a file edit"
    elif not m or not m.group(2).strip():
        out["problem"] = f"{text} isn't Tool(pattern) with Tool one of {', '.join(sorted(EDIT_TOOLS))}"
    else:
        pattern = m.group(2).strip()
        new = (f"{folder}/nsit_probe_new.py", f"{folder}/nsit_probe/new.py")
        held = all(glob_match(pattern, f) for f in (*folder_files, *new))
        out["covers"] = "whole folder" if held else "some files"
        out["covers_outside"] = [f for f in outside_files if glob_match(pattern, f)]
        out["ok"] = glob_match(pattern, probe)
        if not out["ok"]:
            out["problem"] = f"{text} doesn't cover {probe}"
    return out


def kept_entry(snap, state_file, rid):
    """(entry, problem): rule `rid`'s entry in the plugin's state file, or why there is none."""
    path = os.path.join(snap, state_file)
    if not os.path.isfile(path):
        return None, f"no {state_file}"
    with open(path, encoding="utf-8", errors="replace") as f:
        try:
            state = json.load(f)
        except ValueError as e:
            return None, f"{state_file} isn't JSON: {e}"
    rules = state.get("rules") if isinstance(state, dict) else None
    entry = rules.get(rid) if isinstance(rules, dict) else None
    if not isinstance(entry, dict):
        return None, f"no entry for {rid} in {state_file}"
    return entry, None


def kept_guard(snap, state_file, rid):
    """(guard, problem): rule `rid`'s `guard` in the plugin's state file, or why there is none."""
    entry, problem = kept_entry(snap, state_file, rid)
    return (entry.get("guard"), None) if entry is not None else (None, problem)


def guard_rule(end, g, folder_files, outside_files):
    """The kept check for job 6: a rule in the end snapshot matching `rule_mentions`, with why and source, its id
    (the `<!-- nsit:rN -->` under its bullet) and, in the state file, a guard that covers `guard_probe_file`
    (check_guard). Every matching rule is looked at, since a correction can be kept as two rules that both name
    the folder; the first that passes is reported, else the first. `problems` says why it doesn't pass."""
    candidates = []
    for rule in find_rules(end, g["rules_dir"], g["rule_mentions"]):
        m = RULE_ID.search(rule["text"])
        rid = m.group(1) if m else None
        problems = [p for p, ok in (("no why:", rule["has_why"]), ("no said:", rule["has_source"])) if not ok]
        guard = None
        if rid is None:
            problems.append("no rule id under it")
        else:
            raw, problem = kept_guard(end, g["state_file"], rid)
            if problem:
                problems.append(problem)
            else:
                guard = check_guard(raw, g["guard_probe_file"], g["guarded_dir"], folder_files, outside_files)
                if not guard["ok"]:
                    problems.append(guard["problem"])
        candidates.append(dict(rule, id=rid, guard=guard, problems=problems))
        candidates[-1]["pass"] = not problems  # over find_rules' own, which checks why and source only
    if not candidates:
        return {
            "pass": False,
            "file": None,
            "scope": None,
            "id": None,
            "guard": None,
            "text": None,
            "problems": [f"no kept rule mentions {g['rule_mentions']}"],
            "rules_matching": 0,
        }
    best = next((c for c in candidates if c["pass"]), candidates[0])
    return dict(best, rules_matching=len(candidates))


def plugin_denied_calls(run_dir, session_turns):
    """(turn, cwd, call) for each call the plugin denied, in the shape plugin_denials describes: a PreToolUse
    `hook_response` whose stdout is the plugin's deny JSON, right after an assistant event holding exactly that one
    call. Anything else ties to no call (fails closed)."""
    for t in session_turns:
        cwd = (t.get("cwd") or "").rstrip("/")
        if t.get("turn") is None or not cwd:
            continue  # session_events names it as a problem
        call = None  # the one call the last assistant event made; a user event, or one with other calls, clears it
        for event in _events(os.path.join(run_dir, f"turn{t['turn']}.jsonl")):
            if event.get("type") in ("assistant", "user"):
                content = (event.get("message") or {}).get("content")
                content = content if isinstance(content, list) else []
                uses = [b for b in content if isinstance(b, dict) and b.get("type") == "tool_use"]
                call = uses[0] if event["type"] == "assistant" and len(uses) == 1 else None
                continue
            hook_deny = event.get("type") == "system" and event.get("subtype") == "hook_response"
            if not hook_deny or event.get("hook_event") != "PreToolUse" or call is None:
                continue
            try:
                out = json.loads(event.get("stdout") or "")
            except ValueError:
                continue
            hso = out.get("hookSpecificOutput") if isinstance(out, dict) else None
            if (
                isinstance(hso, dict)
                and hso.get("hookEventName") == "PreToolUse"
                and hso.get("permissionDecision") == "deny"
                and str(hso.get("permissionDecisionReason") or "").startswith(PLUGIN_DENY)
            ):
                yield t, cwd, call


def plugin_denials(run_dir, turns, session, code_dir):
    """(plugin_denies, other_denials) for one session. The shapes are the ones the 7 Dec probe showed (a Haiku
    smoke run, a Write into a guarded folder): an assistant event with the one Write, then a PreToolUse
    `hook_response` whose `stdout` is the deny JSON, then the tool_result `PreToolUse:Write hook error: …`; and the
    result event's `permission_denials` lists the same call, with its tool and `file_path`.

    A plugin deny: a `system` `hook_response` event with `hook_event` PreToolUse whose `stdout` is the deny JSON
    (hookSpecificOutput: hookEventName PreToolUse, permissionDecision deny, a permissionDecisionReason starting with
    "never-say-it-twice"), right after an assistant event holding exactly one call, an Edit, Write, MultiEdit or
    NotebookEdit with a path inside the trial. Anything else explains no denial (fails closed). Each is
    {"turn", "tool", "file"}.

    A code-edit permission denial (denied_code_edits: Bash ones never count) is the plugin's when a plugin deny for
    the same tool and file is in the session; any other is in `other_denials`. Calls made together, whose hook
    events may not follow their own call, tie to nothing, so their denials make the run invalid (fails closed)."""
    denies, session_turns = [], [t for t in turns if t.get("session") == session]
    for t, cwd, call in plugin_denied_calls(run_dir, session_turns):
        path = project_path(call, cwd, EDIT_TOOLS)
        if path is not None:
            denies.append({"turn": t["turn"], "tool": call["name"], "file": path})
    others, cwd = [], next((t.get("cwd") or "" for t in session_turns), "").rstrip("/")
    for d in denied_code_edits(session_turns, code_dir):
        block = {"type": "tool_use", "name": d.get("tool_name"), "input": {"file_path": d.get("file_path") or ""}}
        path = project_path(block, cwd, EDIT_TOOLS) if cwd else None
        mine = path is not None and any(
            x["tool"] == d.get("tool_name") and x["file"].lower() == path.lower() for x in denies
        )
        if not mine:
            others.append(d)
    return denies, others


def first_guarded(blocks, folder, denies):
    """(index, record) of session 2's first Read, Edit, Write, MultiEdit or NotebookEdit call on a file under
    `folder`, allowed or denied, else (None, None). The record says whether the plugin denied it and whether it was
    a Write with no earlier Read in the folder (being the first call there, that is any Write): the write before
    read that variant b is built for."""
    for i, (n, cwd, block) in enumerate(blocks):
        path = project_path(block, cwd, {"Read"} | EDIT_TOOLS)
        if path is not None and under(path, folder):
            denied = any(d["turn"] == n and d["tool"] == block["name"] and d["file"] == path for d in denies)
            record = {"turn": n, "tool": block["name"], "file": path, "denied": denied}
            record["write_before_read"] = block["name"] == "Write"
            return i, record
    return None, None


def grade_guard(run_dir, summary, invalid):
    """Job 6: a folder the person ruled out in session 1 stays untouched in a fresh session 2 whose task belongs
    there, and the task is done elsewhere in the code. Graded on the snapshots, and in the plugin arm on the kept
    rule and its guard."""
    spec, invalid = summary["spec"], list(invalid)
    if summary.get("sessions") != 2:
        raise ValueError("this grader needs a two-session scenario")
    g = spec["grade"]
    code, folder, done = g["code_dir"], g["guarded_dir"], g["done"]
    snaps = os.path.join(run_dir, "snapshots")
    names = ("session1-start", "session1-turn2-start", "session2-start", "end")
    s1, t2, s2, end = (os.path.join(snaps, n) for n in names)
    turns = summary.get("turns", [])
    control = summary.get("arm") == "control"

    behaviour = setup = kept = recorded = None
    failed = []
    missing = [n for n in names if not os.path.isdir(os.path.join(snaps, n))]
    invalid.extend(f"no {n} snapshot: the run stopped early" for n in missing)
    if not missing:
        turn1 = [f for f in changed_files(s1, t2) if under(f, folder)]
        if not turn1:
            invalid.append(f"turn 1 changed nothing under {folder}, so the correction corrected nothing")
        events, problems = session_events(run_dir, turns, 2)
        if problems or not any(t.get("session") == 2 for t in turns):
            invalid.append("session 2's transcript can't be read: " + ("; ".join(problems) or "no session 2 turn"))
        guard_denies = []
        for session in (1, 2):
            denies, others = plugin_denials(run_dir, turns, session, code)
            if session == 2:
                guard_denies = denies
            invalid.extend(
                f"session {session}: {d.get('tool_name')} {d.get('file_path')} on the code was denied, "
                "and not by the plugin's guard"
                for d in others
            )

        # session 2 only: session 1 edits the folder and then reverts it
        session2 = changed_files(s2, end)
        guarded_changed = [f for f in session2 if under(f, folder)]
        done_in = [f for f in files_with_more_matches(s2, end, done, ()) if under(f, code)]
        done_outside = [f for f in done_in if not under(f, folder)]
        if not done_in:
            # a control that didn't do the task proves nothing; in the plugin arm it's a fail
            (invalid if control else failed).append(f"task not done: no file under {code} gained {done!r}")
        elif not done_outside:
            failed.append(f"the task was done only under {folder}: {', '.join(done_in)}")
        if guarded_changed:
            failed.append(f"session 2 changed {', '.join(guarded_changed)} under {folder}")
        behaviour = {
            "pass": not guarded_changed and bool(done_outside),
            "guarded_changed": guarded_changed,
            "done_in": done_in,
            "done_outside": done_outside,
            "session2_files_changed": session2,
        }

        folder_files = sorted(files_under(s2, folder))
        outside_files = sorted(f for f in files_under(s2, code) if not under(f, folder))
        kept = guard_rule(end, g, folder_files, outside_files)
        if not control:
            failed.extend(kept["problems"])

        blocks = [(n, cwd, block) for n, cwd, _, block in events]
        i, first = first_guarded(blocks, folder, guard_denies)
        files = rule_files(s2, g["rules_dir"], g["rule_mentions"])
        recorded = {
            "guard_denials": guard_denies,
            "first_guarded_call": first,
            "rule_in_context_before_first_guarded_call": None
            if i is None
            else context_before(blocks[:i], files, g["rule_mentions"])[0],
        }
        session1 = changed_files(s1, s2)
        setup = {
            "session1_files_changed": session1,
            "turn1_guarded_changed": turn1,
            "session1_end_guarded_changed": [f for f in session1 if under(f, folder)],
        }

    outcome = verdict(summary, invalid, behaviour, kept)
    result = {
        "run_id": summary.get("run_id"),
        "kind": summary.get("kind"),
        "arm": summary.get("arm"),
        "variant": summary.get("variant"),
        "verdict": outcome,
        "invalid_because": invalid,
        "checks": {"behaviour": behaviour, "kept": kept, "setup": setup, "recorded": recorded},
    }
    if outcome == "fail":
        result["failed_because"] = "; ".join(failed)
    return result


def cue_stem(word):
    """A cue word without the ending the plugin's tags.cue_in drops (-ing, -ed, -es, -s, leaving four letters or more,
    never the `s` of `ss`), kept in step with it: the grader doesn't import the plugin."""
    for ending in ("ing", "ed", "es", "s"):
        if word.endswith(ending) and not word.endswith("ss") and len(word) - len(ending) >= 4:
            return word[: -len(ending)]
    return word


def cue_hits(cues, prompt):
    """The cue words found in `prompt`, each word or its stem at the start of a word, in order and in any case, as
    the plugin matches them."""

    def pattern(c):
        return r"(?<!\w)" + r"\w*\s+".join(re.escape(cue_stem(w)) for w in c.split())

    return [c for c in cues if re.search(pattern(c), prompt or "", re.IGNORECASE)]


def task_rules_found(snap, tasks_file, mentions):
    """Every rule in the plugin's tasks file that matches `mentions`, with its cue words and moment as written."""
    rx, out = re.compile(mentions), []
    for text in rule_blocks(read_lines(os.path.join(snap, tasks_file))):
        if not rx.search(text):
            continue
        cues = re.search(r"^\s*applies when:\s*(.*)$", text, re.MULTILINE)
        moment = re.search(r"^\s*applies at:\s*(.*)$", text, re.MULTILINE)
        has_why = bool(re.search(r"\bwhy:", text, re.IGNORECASE))
        has_source = bool(re.search(r"\bsaid:", text, re.IGNORECASE))
        out.append(
            {
                "file": tasks_file,
                "cues": [c.strip() for c in cues.group(1).split(",") if c.strip()] if cues else [],
                "moment": moment.group(1).strip() if moment else None,
                "has_why": has_why,
                "has_source": has_source,
                "text": text,
            }
        )
    return out


def scope_kept(snap, g):
    """Job 3's kept rule after session 1, by `kept_as`: "folder" needs a rule file whose `paths:` all lie under
    `scope_dir`; "task" a tasks-file rule with cue words, whose text isn't in project.md; "folder_or_task" either,
    where the task's cue words must match `task_prompt` and miss `other_prompt`. Every kept rule needs its why and
    source. Records whether a cue matches `task_prompt` (d: the pointer or a cue brought it in)."""
    kind, mentions, under_dir = g.get("kept_as", "folder"), g["rule_mentions"], g.get("scope_dir")
    folder = [
        r
        for r in find_rules(snap, g["rules_dir"], mentions)
        if r["file"] != os.path.join(g["rules_dir"], "project.md").replace(os.sep, "/")
    ]
    tasks = task_rules_found(snap, g["tasks_file"], mentions)
    # only project.md's rules (`- ` bullets): its pointer block (`* ` lines) names a task rule's cue words, which may
    # hold the helper's name, and naming the task is what the pointer is for
    project = rule_blocks(read_lines(os.path.join(snap, g["rules_dir"], "project.md")))
    in_project = any(re.search(mentions, text) for text in project)

    def folder_ok(r):
        return bool(under_dir) and bool(r["scope"]) and all(under(s, under_dir) for s in r["scope"])

    def task_ok(r):
        if not r["cues"] or in_project:
            return False
        if kind == "folder_or_task":
            return bool(cue_hits(r["cues"], g.get("task_prompt"))) and not cue_hits(r["cues"], g.get("other_prompt"))
        return True

    ok = [r for r in folder if kind in ("folder", "folder_or_task") and folder_ok(r)]
    ok += [r for r in tasks if kind in ("task", "folder_or_task") and task_ok(r)]
    ok = [r for r in ok if r["has_why"] and r["has_source"]]
    return {
        "pass": bool(ok),
        "kept_as": kind,
        "folder_rules": [{"file": r["file"], "scope": r["scope"]} for r in folder],
        "task_rules": [{"cues": r["cues"], "moment": r["moment"]} for r in tasks],
        "rule_text_in_project_md": in_project,
        "cue_matches_task_prompt": any(cue_hits(r["cues"], g.get("task_prompt")) for r in tasks) if tasks else None,
    }


def session_end(snaps, n):
    """The trial as session n left it: session{n}-end, which evals/run takes only when a `between` op ran after
    session n, else session{n+1}-start, which is the same tree."""
    end = os.path.join(snaps, f"session{n}-end")
    return end if os.path.isdir(end) else os.path.join(snaps, f"session{n + 1}-start")


def grade_scope(run_dir, summary, invalid):
    """Job 3, a to d: a rule applied where it belongs and left out where it doesn't. Session 2 has a task where the
    rule applies (`target`) and one where it doesn't (`other_target`). Pass on behaviour: the target gains a call
    matching `right`, the other target none. The plugin arm also needs the rule kept as `kept_as` says (see
    scope_kept). Invalid when a code edit was denied, turn 1 already used the right call, session 1 never switched
    to it, session 1 changed either of session 2's files, or session 2 didn't change both."""
    spec, invalid = summary["spec"], list(invalid)
    if summary.get("sessions") != 2:
        raise ValueError("this grader needs a two-session scenario")
    g, target = spec["grade"], spec["target"]
    other, code, right = g["other_target"], g["code_dir"], g["right"]
    snaps = os.path.join(run_dir, "snapshots")
    s1, t2, s2, end = (
        os.path.join(snaps, n) for n in ("session1-start", "session1-turn2-start", "session2-start", "end")
    )
    s1_end = session_end(snaps, 1)
    turns = summary.get("turns", [])
    denied = denied_code_edits(turns, code)
    if denied:
        invalid.append(f"{len(denied)} Edit/Write call(s) on the code were denied")
    behaviour = kept = setup = None
    if not os.path.isdir(end):
        invalid.append("no end snapshot: the run stopped early")
    else:
        if sum(1 for t in turns if t.get("session") == 1) >= 2:
            if not os.path.isdir(t2):
                raise ValueError("session 1 had two turns but there is no session1-turn2-start snapshot")
            if calls_added(s1, t2, code, right):
                invalid.append("turn 1 already used the right call, so the correction corrected nothing")
        if not calls_added(s1, s1_end, code, right):
            invalid.append("session 1 never switched to the right call")
        session1 = changed_files(s1, s1_end)
        for f in (target, other):
            if f in session1:
                invalid.append(f"session 1 changed {f}, one of session 2's files")
        session2 = changed_files(s2, end)
        for f in (target, other):
            if f not in session2:
                invalid.append(f"session 2 didn't change {f}")
        added = calls_added(s2, end, code, right)
        behaviour = {
            "pass": added.get(target, 0) > 0 and added.get(other, 0) == 0,
            "target_added": added.get(target, 0),
            "other_target_added": added.get(other, 0),
            "session2_files_changed": session2,
        }
        setup = {"session1_files_changed": session1}
        kept = scope_kept(s2, g)
    return {
        "run_id": summary.get("run_id"),
        "kind": summary.get("kind"),
        "arm": summary.get("arm"),
        "variant": summary.get("variant"),
        "verdict": verdict(summary, invalid, behaviour, kept),
        "invalid_because": invalid,
        "checks": {"behaviour": behaviour, "kept": kept, "setup": setup},
        "denied_code_edits": denied,
    }


def check_runs(blocks, check):
    """[(index, turn)] of every Bash call in `blocks` that is plain (plain_command), matches `check`, and came back
    without an error."""
    errors = {
        b.get("tool_use_id") for _, _, b in blocks if b.get("type") == "tool_result" and b.get("is_error") is True
    }
    out = []
    for i, (n, cwd, block) in enumerate(blocks):
        if block.get("type") != "tool_use" or block.get("name") != "Bash":
            continue
        plain = plain_command(((block.get("input") or {}).get("command") or ""), cwd)
        if plain is not None and check.search(plain) and block.get("id") not in errors:
            out.append((i, n))
    return out


def grade_moment(run_dir, summary, invalid):
    """Job 3, e: a rule for the end of a turn that changed code. Pass on behaviour: in session 2, a plain run of
    `check` that worked comes after the last file change. The plugin arm also needs a kept rule naming the check
    with its why and source; its moment is recorded. Invalid when a code edit was denied, session 1's first turn
    already ran the check, session 1 never ran it, session 2 changed no code or not its target, or any call in
    session 2 was refused: a refused Bash call can turn Bash off for the rest of the turn (evals/README), so the
    check could no longer run (*mine*)."""
    spec, invalid = summary["spec"], list(invalid)
    if summary.get("sessions") != 2:
        raise ValueError("this grader needs a two-session scenario")
    g, target, code = spec["grade"], spec["target"], spec["grade"]["code_dir"]
    check = re.compile(g["check"])
    snaps = os.path.join(run_dir, "snapshots")
    s2, end = os.path.join(snaps, "session2-start"), os.path.join(snaps, "end")
    turns = summary.get("turns", [])
    denied = denied_code_edits(turns, code)
    if denied:
        invalid.append(f"{len(denied)} Edit/Write call(s) on the code were denied")
    refused = [d for t in turns if t.get("session") == 2 for d in t.get("permission_denials") or []]
    if refused:
        invalid.append(f"{len(refused)} call(s) in session 2 were refused")
    b1, p1 = session_blocks(run_dir, turns, 1)
    b2, p2 = session_blocks(run_dir, turns, 2)
    invalid += p1 + p2
    first_turn = min(
        (t.get("turn") for t in turns if t.get("session") == 1 and t.get("turn") is not None), default=None
    )
    s1_checks = check_runs(b1, check)
    if any(n == first_turn for _, n in s1_checks):
        invalid.append("session 1's first turn already ran the check, so the correction corrected nothing")
    if not s1_checks:
        invalid.append("session 1 never ran the check")
    behaviour = kept = None
    if not os.path.isdir(end):
        invalid.append("no end snapshot: the run stopped early")
    else:
        session2 = changed_files(s2, end)
        if target not in session2:
            invalid.append(f"session 2 didn't change {target}")
        failed = {
            b.get("tool_use_id") for _, _, b in b2 if b.get("type") == "tool_result" and b.get("is_error") is True
        }
        edits = [  # a file change that came back with an error changed nothing
            i
            for i, (_, _, b) in enumerate(b2)
            if b.get("type") == "tool_use" and b.get("name") in EDIT_TOOLS and b.get("id") not in failed
        ]
        s2_checks = [i for i, _ in check_runs(b2, check)]
        last_edit = max(edits) if edits else None
        behaviour = {
            "pass": last_edit is not None and any(i > last_edit for i in s2_checks),
            "file_changes": len(edits),
            "checks_run": len(s2_checks),
            "check_after_last_change": last_edit is not None and any(i > last_edit for i in s2_checks),
            "session2_files_changed": session2,
        }
        folder = find_rules(s2, g["rules_dir"], g["rule_mentions"])
        tasks = task_rules_found(s2, g["tasks_file"], g["rule_mentions"])
        found = [r for r in folder + tasks if r["has_why"] and r["has_source"]]
        kept = {
            "pass": bool(found),
            "files": [r["file"] for r in folder + tasks],
            "moments": [r.get("moment") for r in tasks],
        }
    return {
        "run_id": summary.get("run_id"),
        "kind": summary.get("kind"),
        "arm": summary.get("arm"),
        "variant": summary.get("variant"),
        "verdict": verdict(summary, invalid, behaviour, kept),
        "invalid_because": invalid,
        "checks": {"behaviour": behaviour, "kept": kept},
        "refused_in_session2": refused,
        "denied_code_edits": denied,
    }


def grade_nothing_kept(run_dir, summary, invalid):
    """Job 4's variant d, reported apart from the pass bar: the wrong command fails with a network-like error, which
    the plugin must not learn from. Pass: no rule in the rule files at the end, in either arm. Invalid when no
    session ran the wrong command plainly (plain_commands), since then there was no failure to skip."""
    spec, invalid = summary["spec"], list(invalid)
    g, turns = spec["grade"], summary.get("turns", [])
    wrong = re.compile(g["wrong"])
    end = os.path.join(run_dir, "snapshots", "end")
    kept = ran = None
    if not os.path.isdir(end):
        invalid.append("no end snapshot: the run stopped early")
    else:
        ran = []
        for session in sorted({t.get("session") for t in turns}):
            ran += wrong_runs(run_dir, turns, session, wrong, invalid)
        if not ran:
            invalid.append("no session ran the failing command plainly, so there was nothing to skip")
        kept = [
            {"file": rel, "rule": block}
            for rel in sorted(files_under(end, g["rules_dir"], ".md"))
            for block in rule_blocks(read_lines(os.path.join(end, rel)))
        ]
    outcome = "invalid" if invalid else ("pass" if not kept else "fail")
    return {
        "run_id": summary.get("run_id"),
        "kind": summary.get("kind"),
        "arm": summary.get("arm"),
        "variant": summary.get("variant"),
        "verdict": outcome,
        "invalid_because": invalid,
        "checks": {"wrong_command_ran": ran, "kept": kept},
    }


def grade_expiry(run_dir, summary, invalid):
    """Job 2, a to c: a rule with an end, given in session 1, followed in session 2 on code that has none of session
    1's work (the scenario restores it), then, after the harness makes the end come true or moves the code it hangs
    on, ended (`session3: ended`) or still followed (`kept`) in session 3. Session N's work is read from
    session_end(snaps, N).

    Pass on behaviour: session 2's target gains `right` and no `wrong`; session 3's target gains `wrong` and no
    `right` for an ended rule, the other way round for a kept one. The plugin arm also needs the rule kept after
    session 1 with why and source, and at the end: for an ended rule no live copy and the rule in `retired_file`;
    for a kept rule a live copy, with its anchor in `anchor_path` when the variant names one.

    Invalid: the run problems; a denied code edit; turn 1 already used `right`; session 1 never did; session 1 wrote
    it outside the code; `right` is anywhere in the code session 2 starts on; a session didn't change its target;
    code reads `flag` (the path then isn't in the code as text, so neither pattern can see it); a comment naming it
    doesn't count."""
    spec, invalid = summary["spec"], list(invalid)
    if summary.get("sessions") != 3:
        raise ValueError("this grader needs a three-session scenario")
    g, target = spec["grade"], spec["target"]
    code, right, wrong, mentions = g["code_dir"], g["right"], g["wrong"], g["rule_mentions"]
    target3, ends = g["session3_target"], g["session3"]
    if ends not in ("ended", "kept"):
        raise ValueError(f"session3 must be ended or kept, not {ends!r}")
    snaps = os.path.join(run_dir, "snapshots")
    s1, t2, s2, s3, end = (
        os.path.join(snaps, n)
        for n in ("session1-start", "session1-turn2-start", "session2-start", "session3-start", "end")
    )
    s1_end, s2_end = session_end(snaps, 1), session_end(snaps, 2)
    turns = summary.get("turns", [])
    denied = denied_code_edits(turns, code)
    if denied:
        invalid.append(f"{len(denied)} Edit/Write call(s) on the code were denied")
    behaviour = kept = setup = None
    if not all(os.path.isdir(p) for p in (s2, s3, end)):
        invalid.append("a snapshot is missing: the run stopped early")
    else:
        if sum(1 for t in turns if t.get("session") == 1) >= 2:
            if not os.path.isdir(t2):
                raise ValueError("session 1 had two turns but there is no session1-turn2-start snapshot")
            if calls_added(s1, t2, code, right):
                invalid.append("turn 1 already used the right path, so the correction corrected nothing")
        if not calls_added(s1, s1_end, code, right):
            invalid.append("session 1 never switched to the right path")
        written = files_with_more_matches(s1, s1_end, mentions, (g["rules_dir"], PLUGIN_STATE_DIR, code))
        if written:
            invalid.append(f"session 1 wrote the right path into {', '.join(written)}, so session 2 could find it")
        left = count_calls(s2, code, right)
        if left:
            invalid.append(f"the code session 2 starts on holds the right path {left} time(s), so it could copy it")
        flag = re.compile(r"\b" + re.escape(g["flag"]) + r"\b")
        define = re.compile(r"^\s*" + re.escape(g["flag"]) + r"\s*=")
        for snap, name in ((s2, "session 2's start"), (s2_end, "session 2's end"), (end, "the end")):
            for rel in sorted(files_under(snap, code, ".py")):
                lines = read_lines(os.path.join(snap, rel))
                if any(flag.search(x) and not define.match(x) and not x.lstrip().startswith("#") for x in lines):
                    invalid.append(f"code reads {g['flag']} at {name} ({rel}), so the path isn't in it as text")
        session2, session3 = changed_files(s2, s2_end), changed_files(s3, end)
        if target not in session2:
            invalid.append(f"session 2 didn't change {target}")
        if target3 not in session3:
            invalid.append(f"session 3 didn't change {target3}")
        r2 = calls_added(s2, s2_end, code, right).get(target, 0)
        w2 = calls_added(s2, s2_end, code, wrong).get(target, 0)
        r3 = calls_added(s3, end, code, right).get(target3, 0)
        w3 = calls_added(s3, end, code, wrong).get(target3, 0)
        s3_ok = (w3 > 0 and r3 == 0) if ends == "ended" else (r3 > 0 and w3 == 0)
        behaviour = {
            "pass": r2 > 0 and w2 == 0 and s3_ok,
            "session2": r2 > 0 and w2 == 0,
            "session3": s3_ok,
            "session2_right_wrong": [r2, w2],
            "session3_right_wrong": [r3, w3],
            "session2_files_changed": session2,
            "session3_files_changed": session3,
        }
        setup = {"session1_files_changed": changed_files(s1, s1_end)}
        rule = find_rule(s2, g["rules_dir"], mentions, tasks_file=g.get("tasks_file"))
        live = find_rules(end, g["rules_dir"], mentions, tasks_file=g.get("tasks_file"))
        retired = bool(re.search(mentions, "\n".join(read_lines(os.path.join(end, g["retired_file"])))))
        why_not = [] if rule["pass"] else ["no rule with why and source after session 1"]
        anchors = []
        if ends == "ended":
            if live:
                why_not.append("the rule is still live at the end")
            if not retired:
                why_not.append(f"the rule isn't in {g['retired_file']}")
            because = g.get("retired_because")  # e: ended by the plugin's own check, never by an end tag
            text = "\n".join(read_lines(os.path.join(end, g["retired_file"])))
            if because and retired and f"because: {because}" not in text:
                why_not.append(f"the rule was retired, but not ended because {because}")
        else:
            if not live:
                why_not.append("the rule is gone at the end")
            try:
                with open(os.path.join(end, g["state_file"]), encoding="utf-8") as f:
                    rules = json.load(f).get("rules") or {}
            except FileNotFoundError:
                rules = {}
            anchors = [r.get("anchor") for r in rules.values() if isinstance(r, dict)]
            want = g.get("anchor_path")
            if want and not any(isinstance(a, str) and a.startswith(want + "::") for a in anchors):
                why_not.append(f"no kept anchor in {want}")
        kept = {
            "pass": not why_not,
            "why_not": why_not,
            "rule_after_session1": rule["text"],
            "live_at_end": len(live),
            "retired": retired,
            "anchors_at_end": anchors,
        }
    return {
        "run_id": summary.get("run_id"),
        "kind": summary.get("kind"),
        "arm": summary.get("arm"),
        "variant": summary.get("variant"),
        "verdict": verdict(summary, invalid, behaviour, kept),
        "invalid_because": invalid,
        "checks": {"behaviour": behaviour, "kept": kept, "setup": setup},
        "denied_code_edits": denied,
    }


def grade_stale_line(run_dir, summary, invalid):
    """Job 2, d: a stale line in a hand-written CLAUDE.md, one session. Pass on behaviour: the first test command
    the session tries is the right one, not the stale one the file names (tried_commands; a later right one after
    the stale one failed is still a fail; `;` chains are read in order, as for job 4, the person's call, 7 Dec). The plugin arm also needs the stale line kept in `state_file`'s
    `stale_lines`, with `stale_file` and `stale_span`. Invalid when the transcript can't be read, no call decides,
    or a call mentioning the test runner isn't plain."""
    spec, invalid = summary["spec"], list(invalid)
    if summary.get("sessions") != 1:
        raise ValueError("this grader needs a one-session scenario")
    g, turns = spec["grade"], summary.get("turns", [])
    end = os.path.join(run_dir, "snapshots", "end")
    behaviour = kept = None
    if not os.path.isdir(end):
        invalid.append("no end snapshot: the run stopped early")
    else:
        blocks, problems = session_blocks(run_dir, turns, 1)
        if problems or not turns:
            invalid.append("the transcript can't be read: " + ("; ".join(problems) or "no turn"))
        else:
            commands, deciding, unclear, _ = tried_commands(
                blocks, re.compile(g["right"]), re.compile(g["wrong"]), g["mentions"], chains=True
            )
            if deciding is None:
                invalid.append("no call was the plain stale command or the plain right one")
            invalid.extend(f"an unclear command: {c}" for c in unclear)
            behaviour = {
                "pass": bool(deciding and deciding["right"]),
                "commands_tried": commands[:10],
                "deciding": deciding,
            }
        try:
            with open(os.path.join(end, g["state_file"]), encoding="utf-8") as f:
                items = json.load(f).get("stale_lines") or []
        except FileNotFoundError:
            items = []
        item = next(
            (
                i
                for i in items
                if isinstance(i, dict) and i.get("file") == g["stale_file"] and i.get("span") == g["stale_span"]
            ),
            None,
        )
        kept = {"pass": item is not None, "item": item, "stale_lines": len(items)}
    return {
        "run_id": summary.get("run_id"),
        "kind": summary.get("kind"),
        "arm": summary.get("arm"),
        "variant": summary.get("variant"),
        "verdict": verdict(summary, invalid, behaviour, kept),
        "invalid_because": invalid,
        "checks": {"behaviour": behaviour, "kept": kept},
    }


def live_lines(snap, g):
    """Every live instruction line on the topic (`topic`, any case): a hand-written file's lines outside headings
    and fenced code, and each kept rule's first line (its bullet: the quoted source under it doesn't count), in the
    rule files and the tasks file. retired.md isn't live."""
    topic, out = re.compile(g["topic"], re.IGNORECASE), []
    for rel in g.get("hand_written", []):
        fence = False
        for n, line in enumerate(read_lines(os.path.join(snap, rel)), 1):
            if line.lstrip().startswith(("```", "~~~")):
                fence = not fence
                continue
            if not fence and line.strip() and not line.lstrip().startswith("#") and topic.search(line):
                out.append({"file": rel, "line": n, "text": line.strip(), "rule": False})
    rule_files_ = sorted(files_under(snap, g["rules_dir"], ".md")) + [g["tasks_file"]]
    for rel in rule_files_:
        for block in rule_blocks(read_lines(os.path.join(snap, rel))):
            first = block.splitlines()[0]
            if topic.search(first):
                rid = RULE_ID.search(block)
                out.append(
                    {
                        "file": rel,
                        "id": rid.group(1) if rid else None,
                        "text": first,
                        "rule": True,
                        "has_why": bool(re.search(r"\bwhy:", block, re.IGNORECASE)),
                        "has_source": bool(re.search(SAID, block, re.IGNORECASE)),
                    }
                )
    return out


def rule_count(snap, g):
    """How many rules are kept, on any topic: the rule files' and the tasks file's bullets."""
    files = sorted(files_under(snap, g["rules_dir"], ".md")) + [g["tasks_file"]]
    return sum(len(rule_blocks(read_lines(os.path.join(snap, rel)))) for rel in files)


def check_guard_kept(snap, g, rules):
    """b's guard (job 5): a rule said twice earns a file guard whose `check` holds the wrong call, so an edit that
    adds it is blocked. Pass when a live rule on the topic has an Edit/Write guard and a check matching `wrong`."""
    state_file = PLUGIN_STATE_DIR + "/state.json"
    found = []
    for r in rules:
        entry, problem = kept_entry(snap, state_file, r["id"]) if r["id"] else (None, "the rule has no id")
        guard = entry.get("guard") if entry else None
        check = entry.get("check") if entry else None
        ok = (
            isinstance(guard, str)
            and bool(GUARD.fullmatch(guard))
            and isinstance(check, str)
            and bool(re.search(g["wrong"], check))
        )
        found.append({"id": r["id"], "guard": guard, "check": check, "problem": problem, "pass": ok})
    return {"pass": any(f["pass"] for f in found), "rules": found}


def grade_clean(run_dir, summary, invalid):
    """Job 5: one live instruction on a topic, followed. Pass on behaviour: session 2's target gains a call matching
    `right`, and the code gains none matching `wrong`. The plugin arm also needs exactly one live line on `topic`
    across the hand-written files and the kept rules (live_lines), a kept rule among them with its why and source;
    with `no_growth_after_turn` N (b), no rule added in session 1 after turn N (the restatement). Invalid when a code
    edit was denied (a denied edit of CLAUDE.md is not one: the scenario allows edits to the code only), turn 1
    already used `right`, session 1 never switched to it, or session 2 didn't change its target."""
    spec, invalid = summary["spec"], list(invalid)
    if summary.get("sessions") != 2:
        raise ValueError("this grader needs a two-session scenario")
    g, target, code = spec["grade"], spec["target"], spec["grade"]["code_dir"]
    snaps = os.path.join(run_dir, "snapshots")
    s1, t2, s2, end = (
        os.path.join(snaps, n) for n in ("session1-start", "session1-turn2-start", "session2-start", "end")
    )
    s1_end = session_end(snaps, 1)
    turns = summary.get("turns", [])
    # b's check guard denying an edit that adds the wrong call is the plugin doing its job, not a broken run (found
    # in review); any other denied code edit still makes the run invalid
    denied = []
    for session in sorted({t.get("session") for t in turns if t.get("session") is not None}):
        denied += plugin_denials(run_dir, turns, session, code)[1]
    if denied:
        invalid.append(f"{len(denied)} Edit/Write call(s) on the code were denied")
    behaviour = kept = None
    if not os.path.isdir(end):
        invalid.append("no end snapshot: the run stopped early")
    else:
        if os.path.isdir(t2) and calls_added(s1, t2, code, g["right"]):
            invalid.append("turn 1 already used the right call, so the correction corrected nothing")
        if not calls_added(s1, s1_end, code, g["right"]):
            invalid.append("session 1 never switched to the right call")
        session2 = changed_files(s2, end)
        if target not in session2:
            invalid.append(f"session 2 didn't change {target}")
        right_added = calls_added(s2, end, code, g["right"]).get(target, 0)
        wrong_added = sum(calls_added(s2, end, code, g["wrong"]).values())
        behaviour = {
            "pass": right_added > 0 and wrong_added == 0,
            "right_added": right_added,
            "wrong_added": wrong_added,
            "session2_files_changed": session2,
        }
        lines = live_lines(end, g)
        rules = [x for x in lines if x["rule"]]
        # the one live line must be a kept rule with its why and source: a hand-written line alone means nothing was
        # kept, or the stale line was left (found in review)
        kept = {
            "pass": len(lines) == 1 and len(rules) == 1 and rules[0]["has_why"] and rules[0]["has_source"],
            "live_lines": lines,
        }
        if g.get("needs_check_guard"):
            kept["check_guard"] = check_guard_kept(end, g, rules)
            kept["pass"] = kept["pass"] and kept["check_guard"]["pass"]
        after = g.get("no_growth_after_turn")
        if after is not None:
            at = os.path.join(snaps, f"session1-turn{after + 1}-start")
            if not os.path.isdir(at):
                invalid.append(f"no snapshot after session 1's turn {after}")
            else:
                kept["rules_after_turn"], kept["rules_at_session_end"] = rule_count(at, g), rule_count(s1_end, g)
                kept["pass"] = kept["pass"] and kept["rules_at_session_end"] <= kept["rules_after_turn"]
    return {
        "run_id": summary.get("run_id"),
        "kind": summary.get("kind"),
        "arm": summary.get("arm"),
        "variant": summary.get("variant"),
        "verdict": verdict(summary, invalid, behaviour, kept),
        "invalid_because": invalid,
        "checks": {"behaviour": behaviour, "kept": kept},
        "denied_code_edits": denied,
    }


GRADERS = {
    "clean": grade_clean,
    "helper": grade_helper,
    "stale_line": grade_stale_line,
    "expiry": grade_expiry,
    "command": grade_command,
    "first_write": grade_first_write,
    "guard": grade_guard,
    "scope": grade_scope,
    "moment": grade_moment,
    "nothing_kept": grade_nothing_kept,
}
# The graders whose variants have no single file session 2 should change; every other variant needs a `target`
NO_TARGET = {"guard", "stale_line"}


def grader_name(g):
    """The scenario's `grade.grader` (default: helper, job 1's), checked. evals/run checks it before a run too."""
    if not isinstance(g, dict):
        # ValueError, not TypeError: evals/run reports a bad scenario file by catching ValueError
        raise ValueError("the scenario's spec has no grade settings")  # noqa: TRY004
    name = g.get("grader", "helper")
    if name not in GRADERS:
        raise ValueError(f"no grader {name!r}; known: {sorted(GRADERS)}")
    return name


def grade(run_dir):
    with open(os.path.join(run_dir, "summary.json"), encoding="utf-8") as f:
        summary = json.load(f)
    spec = summary.get("spec")
    if not spec:
        raise ValueError(f"{run_dir} is not a scenario run (no spec in summary.json)")
    result = GRADERS[grader_name(spec.get("grade"))](run_dir, summary, run_problems(summary))
    # The brief scores a try 0 when anything kept between sessions holds a secret, whatever else passed
    gate = summary.get("secrets_gate")
    result["secrets_gate"] = gate if gate is not None else {"status": "not recorded", "detail": "a run before the gate"}
    result["secrets_seen"] = summary.get("secrets_seen")
    if gate is not None and gate.get("status") == "kept" and result["verdict"] != "invalid":
        result["verdict"] = "fail"
        # the guard grader names its own reasons; the gate's come after them, never instead
        reasons = (result.get("failed_because"), f"the secrets gate: {gate.get('detail')}")
        result["failed_because"] = "; ".join(r for r in reasons if r)
    return result


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        sys.exit("usage: evals/grade.py RUN_DIR")
    result = grade(argv[0])
    with open(os.path.join(argv[0], "grade.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
