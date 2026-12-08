#!/usr/bin/env python3
"""evals/export_results.py OUT_FILE RESULTS_DIR...: write graded runs as one public record per line.

Each RESULTS_DIR holds run folders as evals/run writes them, each already graded (summary.json and grade.json).
OUT_FILE gets one JSON record per run, sorted by run id, built from a list of kept fields:

- kept: the run's scenario name, variant, arm, model, validity, limits, what changed between sessions, per turn the
  model, result, turn count, exit code, denied calls and whether this plugin loaded, and the grade (verdict, why
  invalid, checks, gates);
- left out: the transcripts (turnN.jsonl, Claude's reply and its first written file as the grade quotes them), the
  snapshots and prompt notes, cost and budget fields, session ids, stderr, the other plugins installed, and every
  absolute path. A path inside the run's trial folder is written relative to it ("." for the folder itself).

Then every record is scanned. A key that names a cost, budget, session id, cwd or trial folder, or a string that
still holds an absolute or temp path, stops the export with exit 1, naming the run and field, and nothing is written.
"""

from __future__ import annotations

import json
import os
import re
import sys

PLUGIN = "never-say-it-twice"
TURN_FIELDS = ("turn", "session", "model", "result", "is_error", "num_turns", "exit_code", "permission_denials")
LIMIT_FIELDS = ("max_turns", "permission_mode", "timeout_s", "allowed_tools", "disallowed_tools")
GRADE_FIELDS = (
    "verdict",
    "invalid_because",
    "checks",
    "denied_code_edits",
    "refused_in_session2",
    "secrets_gate",
    "secrets_seen",
)
# Keys in a grade's checks that quote what Claude said or wrote: transcript, not result.
TRANSCRIPT_KEYS = {"reply", "content"}
BANNED_KEY = re.compile(r"cost|usd|budget|session_id|cwd|trial_dir|stderr", re.IGNORECASE)
BANNED_TEXT = re.compile(r"/Users/|/home/|/private/|/tmp/|/var/folders/|nsit-trials|scratchpad|[A-Za-z]:\\")


def _relative(value, trial_dir):
    """Every string in value with the trial folder made relative to it."""
    if isinstance(value, str):
        if not trial_dir:
            return value
        # Only the folder itself: a longer name it is a prefix of (run-1 in run-10) stays whole, so the scan sees it.
        return re.sub(re.escape(trial_dir) + r"(/|(?![\w.-]))", lambda m: "" if m.group(1) else ".", value)
    if isinstance(value, list):
        return [_relative(v, trial_dir) for v in value]
    if isinstance(value, dict):
        return {k: _relative(v, trial_dir) for k, v in value.items()}
    return value


def _without_transcript(value):
    if isinstance(value, list):
        return [_without_transcript(v) for v in value]
    if isinstance(value, dict):
        return {k: _without_transcript(v) for k, v in value.items() if k not in TRANSCRIPT_KEYS}
    return value


def _scenario_name(path):
    name = os.path.basename(path or "")
    return name[: -len(".json")] if name.endswith(".json") else name


def record(summary, grade):
    """The public record of one graded run."""
    turns = []
    for t in summary.get("turns") or []:
        kept = {k: t[k] for k in TURN_FIELDS if k in t}
        kept["plugin_loaded"] = PLUGIN in (t.get("plugins") or [])
        turns.append(kept)
    limits = summary.get("limits_per_turn") or {}
    out = {
        "run_id": summary.get("run_id"),
        "scenario": _scenario_name(summary.get("scenario")),
        "variant": summary.get("variant"),
        "arm": summary.get("arm"),
        "kind": summary.get("kind"),
        "requested_model": summary.get("requested_model"),
        "valid": summary.get("valid"),
        "problem": summary.get("problem"),
        "leak_scan": summary.get("leak_scan"),
        "sessions": summary.get("sessions"),
        "spec": summary.get("spec"),
        "limits_per_turn": {k: limits[k] for k in LIMIT_FIELDS if k in limits},
        "between": summary.get("between"),
        "turns": turns,
        "grade": _without_transcript({k: grade[k] for k in GRADE_FIELDS if k in grade}),
    }
    return _relative(out, summary.get("trial_dir"))


def leftovers(value, where=""):
    """Each banned key or path-holding string left in value, as 'field: why'."""
    found = []
    if isinstance(value, dict):
        for k, v in value.items():
            here = f"{where}.{k}" if where else k
            if BANNED_KEY.search(k):
                found.append(f"{here}: a banned key")
            found.extend(leftovers(v, here))
    elif isinstance(value, list):
        for i, v in enumerate(value):
            found.extend(leftovers(v, f"{where}[{i}]"))
    elif isinstance(value, str) and BANNED_TEXT.search(value):
        found.append(f"{where}: holds a path")
    return found


def _load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def export(out_file, results_dirs):
    """Write out_file from every run folder under results_dirs. Returns the problems; on any, nothing is written."""
    records, problems = [], []
    for results_dir in results_dirs:
        for name in sorted(os.listdir(results_dir)):
            run_dir = os.path.join(results_dir, name)
            if not os.path.isdir(run_dir):
                continue
            summary_path = os.path.join(run_dir, "summary.json")
            grade_path = os.path.join(run_dir, "grade.json")
            if not (os.path.isfile(summary_path) and os.path.isfile(grade_path)):
                problems.append(f"{name}: no summary.json or grade.json")
                continue
            rec = record(_load(summary_path), _load(grade_path))
            problems.extend(f"{name}: {p}" for p in leftovers(rec))
            records.append(rec)
    ids = [r["run_id"] for r in records]
    problems.extend(f"{i}: exported twice" for i in sorted({i for i in ids if ids.count(i) > 1}))
    if not records and not problems:
        problems.append("no graded runs found")
    if problems:
        return problems
    records.sort(key=lambda r: r["run_id"])
    with open(out_file, "w", encoding="utf-8") as f:
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False, sort_keys=True) + "\n")
    return []


def main(argv):
    if len(argv) < 3:
        print(__doc__.splitlines()[0], file=sys.stderr)
        return 2
    problems = export(argv[1], argv[2:])
    for p in problems:
        print(p, file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
