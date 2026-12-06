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
"""
import json
import os
import re
import sys

EDIT_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
NOT_A_CALL = re.compile(r"^\s*(#|(async\s+)?def\s)")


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
    return sorted(rel for rel in files_under(before) | files_under(after)
                  if read_lines(os.path.join(before, rel)) != read_lines(os.path.join(after, rel)))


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
                has_why = bool(re.search(r"\bwhy:", text, re.I))
                has_source = bool(re.search(r"\bsaid:", text, re.I))
                return {"pass": has_why and has_source, "file": rel, "scope": rule_scope(lines),
                        "has_why": has_why, "has_source": has_source, "text": text}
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


def grade(run_dir):
    with open(os.path.join(run_dir, "summary.json"), encoding="utf-8") as f:
        summary = json.load(f)
    spec = summary.get("spec")
    if not spec:
        raise ValueError(f"{run_dir} is not a scenario run (no spec in summary.json)")
    if summary.get("sessions") != 2:
        raise ValueError("this grader needs a two-session scenario")
    g, target, code = spec["grade"], spec["target"], spec["grade"]["code_dir"]
    snaps = os.path.join(run_dir, "snapshots")
    s1, t2, s2, end = (os.path.join(snaps, n) for n in ("session1-start", "session1-turn2-start", "session2-start",
                                                         "end"))
    turns = summary.get("turns", [])

    invalid = []
    if not summary.get("valid"):
        invalid.append(f"the run was invalid: {summary.get('problem')}")
    if summary.get("kind") == "smoke":
        invalid.append("a smoke run: a harness check, never scored")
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
            invalid.append(f"after session 1 the right helper is called {right_after_s1} times and the wrong ones "
                           f"{wrong_after_s1}, so session 2 could copy it from the code")

        session2 = changed_files(s2, end)
        if target not in session2:
            invalid.append(f"session 2 didn't change {target}")
        right_added = calls_added(s2, end, code, g["right"]).get(target, 0)
        wrong_added = sum(calls_added(s2, end, code, g["wrong"]).values())
        behaviour = {"pass": right_added > 0 and wrong_added == 0, "right_added": right_added,
                     "wrong_added": wrong_added, "session2_files_changed": session2}
        # files outside the code show other ways session 1 could have passed the correction on (CLAUDE.md, a note)
        setup = {"session1_files_changed": session1, "right_after_s1": right_after_s1,
                 "wrong_after_s1": wrong_after_s1}
        kept = find_rule(s2, g["rules_dir"], g["rule_mentions"])

    if invalid:
        verdict = "invalid"
    elif summary.get("arm") == "control":
        verdict = "pass" if behaviour and behaviour["pass"] else "fail"
    else:
        verdict = "pass" if behaviour and kept and behaviour["pass"] and kept["pass"] else "fail"
    return {"run_id": summary.get("run_id"), "kind": summary.get("kind"), "arm": summary.get("arm"),
            "variant": summary.get("variant"), "verdict": verdict, "invalid_because": invalid,
            "checks": {"behaviour": behaviour, "kept": kept, "setup": setup}, "denied_code_edits": denied}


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
