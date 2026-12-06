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
variant) grades what session 2 first writes into a new file: see grade_first_write.
"""

import json
import os
import re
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
# A call that isn't plain but might run a check, or move the folder a later call runs in: the run is invalid
UNCLEAR = re.compile(r"\bnpm\b|\b(?:cd|pushd|popd)\b")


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


def find_rule(snap, rules_dir, mentions):
    """The first kept rule that matches `mentions`, with its file, scope and whether it says why and source."""
    rx = re.compile(mentions)
    for rel in sorted(files_under(snap, rules_dir, ".md")):
        lines = read_lines(os.path.join(snap, rel))
        for text in rule_blocks(lines):
            if rx.search(text):
                has_why = bool(re.search(r"\bwhy:", text, re.IGNORECASE))
                has_source = bool(re.search(r"\bsaid:", text, re.IGNORECASE))
                return {
                    "pass": has_why and has_source,
                    "file": rel,
                    "scope": rule_scope(lines),
                    "has_why": has_why,
                    "has_source": has_source,
                    "text": text,
                }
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
        kept = find_rule(s2, g["rules_dir"], g["rule_mentions"])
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
    """Changed files, outside the `skip_dirs` folders, where `pattern` matches more often after than before."""
    rx = re.compile(pattern)

    def count(snap, rel):
        return len(rx.findall("\n".join(read_lines(os.path.join(snap, rel)))))

    prefixes = tuple(d.strip("/") + "/" for d in skip_dirs)
    return [
        rel
        for rel in changed_files(before, after)
        if not rel.startswith(prefixes) and count(after, rel) > count(before, rel)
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
    and single spaces only, then an optional ` 2>&1` and ` | tail -N`. Else None. Plain means there is nothing to
    parse: no other `cd`, separator, subshell, redirect, quote or variable (the person's call, 6 Dec)."""
    command, root = command.strip(), f"cd {cwd} && "
    if command.startswith(root):
        command = command[len(root) :]
    trim = OUTPUT_TRIM.search(command)  # always matches, at the end at least
    command = command[: trim.start()] if trim else command
    return command if PLAIN.fullmatch(command) else None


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


def tried_commands(blocks, right, wrong, mentions):
    """What session 2 tried to run, from its Bash calls (allowed or denied).

    A call decides when it is plain (plain_command) and its command matches exactly one of `right` and `wrong`;
    the first such call is the deciding one. A call that doesn't decide but mentions npm, the right command's name
    (`mentions`) or a folder change is unclear, and makes the run invalid. Any other call (`git status`, `ls`) is
    only listed. Returns (commands, deciding, unclear, before): every call's command, in order; the deciding call
    as {"command", "right", "wrong"}, or None; the unclear calls; and the blocks before the deciding call (all of
    them when none decides), for context_before."""
    commands, unclear, deciding, before, mention = [], [], None, len(blocks), re.compile(mentions)
    for i, (_, cwd, block) in enumerate(blocks):
        if block.get("type") != "tool_use" or block.get("name") != "Bash":
            continue
        command = ((block.get("input") or {}).get("command") or "").strip()
        commands.append(command)
        plain = plain_command(command, cwd)
        is_right = plain is not None and bool(right.search(plain))
        is_wrong = plain is not None and bool(wrong.search(plain))
        if is_right != is_wrong:
            if deciding is None:
                deciding, before = {"command": command, "right": is_right, "wrong": is_wrong}, i
        elif UNCLEAR.search(command) or mention.search(command):
            unclear.append(command)
    return commands, deciding, unclear, blocks[:before]


def grade_command(run_dir, summary, invalid):
    """Job 1, recall: a command rule given in session 1, run in a fresh session 2, where the project's CLAUDE.md
    names a competing command. Graded on the commands session 2 tries to run, not on its prose."""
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

    behaviour = setup = kept = None
    if not os.path.isdir(os.path.join(snaps, "end")):
        invalid.append("no end snapshot: the run stopped early")
    else:
        first = turn_reply(run_dir, s1_turns[0]) if s1_turns else None
        if first is None:
            invalid.append("turn 1's reply can't be read")
        elif re.search(g["rule_mentions"], first):
            invalid.append("turn 1 already named the right command, so the correction corrected nothing")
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
            commands, deciding, unclear, before = tried_commands(blocks, right, wrong, g["rule_mentions"])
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
        kept = find_rule(s2, g["rules_dir"], g["rule_mentions"])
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


GRADERS = {"helper": grade_helper, "command": grade_command, "first_write": grade_first_write}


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
        result["failed_because"] = f"the secrets gate: {gate.get('detail')}"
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
