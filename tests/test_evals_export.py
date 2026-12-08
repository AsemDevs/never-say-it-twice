from __future__ import annotations

import glob
import importlib.machinery
import importlib.util
import json
import os
import shutil
import tempfile
import unittest
from typing import Any

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_loader = importlib.machinery.SourceFileLoader("evals_export", os.path.join(REPO, "evals", "export_results.py"))
_spec = importlib.util.spec_from_loader(_loader.name, _loader)
assert _spec is not None
export: Any = importlib.util.module_from_spec(_spec)
_loader.exec_module(export)

TRIAL = "/Users/Shared/nsit-trials/run-1"
SUMMARY = {
    "run_id": "run-1",
    "kind": "scenario",
    "arm": "plugin",
    "scenario": "/private/tmp/x/scratchpad/clone/evals/scenarios/job1-correction.json",
    "variant": "a",
    "spec": {"target": "shop/orders.py"},
    "requested_model": "claude-sonnet-5-5",
    "trial_dir": TRIAL,
    "valid": True,
    "problem": None,
    "sessions": 2,
    "between": [{"op": "restore", "path": "shop"}],
    "limits_per_turn": {"max_turns": 30, "max_budget_usd": 1.0, "permission_mode": "dontAsk", "timeout_s": 900},
    "leak_scan": "clean",
    "turns": [
        {
            "apiKeySource": "apiKeyHelper",
            "model": "claude-sonnet-5-5",
            "session_id": "175f22e2",
            "cwd": TRIAL,
            "plugins": ["never-say-it-twice", "someone-elses-plugin"],
            "result": "success",
            "is_error": False,
            "num_turns": 3,
            "total_cost_usd": 0.02,
            "permission_denials": [{"tool_name": "Read", "file_path": TRIAL + "/CLAUDE.md"}],
            "turn": 1,
            "session": 1,
            "exit_code": 0,
            "stderr_tail": "",
            "prompt_note": "notes/turn1.json",
        }
    ],
}
GRADE = {
    "run_id": "run-1",
    "verdict": "pass",
    "invalid_because": [],
    "checks": {
        "behaviour": {"pass": True, "reply": "Sure, here is…", "first_write": {"content": "x = 1\n", "right": True}},
        "commands_tried": ["cd " + TRIAL + " && npm test"],
    },
    "secrets_gate": {"status": "clean", "detail": None},
    "secrets_seen": [],
}


class Record(unittest.TestCase):
    def setUp(self):
        self.rec = export.record(SUMMARY, GRADE)
        self.text = json.dumps(self.rec)

    def test_leaves_out_costs_sessions_paths_and_other_plugins(self):
        for word in ("cost", "budget", "session_id", "cwd", "trial_dir", "stderr", "apiKeySource", "someone-elses"):
            self.assertNotIn(word, self.text)
        self.assertNotIn("/Users/", self.text)
        self.assertNotIn("/private/", self.text)
        self.assertEqual(export.leftovers(self.rec), [])

    def test_leaves_out_what_claude_said_or_wrote(self):
        behaviour = self.rec["grade"]["checks"]["behaviour"]
        self.assertNotIn("reply", behaviour)
        self.assertEqual(behaviour["first_write"], {"right": True})

    def test_keeps_the_result(self):
        self.assertEqual(self.rec["scenario"], "job1-correction")
        self.assertEqual(self.rec["grade"]["verdict"], "pass")
        self.assertEqual(self.rec["limits_per_turn"], {"max_turns": 30, "permission_mode": "dontAsk", "timeout_s": 900})
        turn = self.rec["turns"][0]
        self.assertTrue(turn["plugin_loaded"])
        self.assertEqual(turn["num_turns"], 3)

    def test_trial_paths_become_relative(self):
        self.assertEqual(self.rec["turns"][0]["permission_denials"][0]["file_path"], "CLAUDE.md")
        self.assertEqual(self.rec["grade"]["checks"]["commands_tried"], ["cd . && npm test"])

    def test_another_trial_whose_name_starts_the_same_stays_whole_and_is_caught(self):
        other = TRIAL + "0/f.py"  # run-10 next to run-1
        rec = export.record(SUMMARY, dict(GRADE, invalid_because=[other, TRIAL]))
        self.assertEqual(rec["grade"]["invalid_because"], [other, "."])
        self.assertEqual(export.leftovers(rec), ["grade.invalid_because[0]: holds a path"])


class Leftovers(unittest.TestCase):
    def test_names_each_banned_key_and_path(self):
        found = export.leftovers({"a": [{"total_cost_usd": 1}], "b": "see /home/dana/x", "c": "fine"})
        self.assertEqual(found, ["a[0].total_cost_usd: a banned key", "b: holds a path"])


class Export(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)
        self.results = os.path.join(self.tmp, "results")
        self.out = os.path.join(self.tmp, "out.jsonl")

    def _run(self, name, summary, grade):
        run_dir = os.path.join(self.results, name)
        os.makedirs(run_dir)
        for file, data in (("summary.json", summary), ("grade.json", grade)):
            with open(os.path.join(run_dir, file), "w", encoding="utf-8") as f:
                json.dump(data, f)

    def test_writes_one_sorted_line_per_run(self):
        self._run("run-2", dict(SUMMARY, run_id="run-2"), GRADE)
        self._run("run-1", SUMMARY, GRADE)
        self.assertEqual(export.export(self.out, [self.results]), [])
        with open(self.out, encoding="utf-8") as f:
            ids = [json.loads(line)["run_id"] for line in f]
        self.assertEqual(ids, ["run-1", "run-2"])

    def test_a_path_outside_the_trial_stops_the_export(self):
        grade = dict(GRADE, invalid_because=["denied: /Users/dana/elsewhere/file"])
        self._run("run-1", SUMMARY, grade)
        problems = export.export(self.out, [self.results])
        self.assertEqual(problems, ["run-1: grade.invalid_because[0]: holds a path"])
        self.assertFalse(os.path.exists(self.out))

    def test_an_ungraded_run_stops_the_export(self):
        os.makedirs(os.path.join(self.results, "run-1"))
        self.assertEqual(export.export(self.out, [self.results]), ["run-1: no summary.json or grade.json"])
        self.assertFalse(os.path.exists(self.out))


class CommittedResults(unittest.TestCase):
    def test_each_committed_record_is_clean(self):
        files = glob.glob(os.path.join(REPO, "evals", "graded", "*.jsonl"))
        self.assertTrue(files)
        for path in files:
            with open(path, encoding="utf-8") as f:
                for n, line in enumerate(f, 1):
                    rec = json.loads(line)
                    self.assertEqual(export.leftovers(rec), [], f"{os.path.basename(path)} line {n}")


if __name__ == "__main__":
    unittest.main()
