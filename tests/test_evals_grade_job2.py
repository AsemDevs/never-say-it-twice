"""Job 2's graders on made-up runs: `stale_line` (d: a stale line in a hand-written CLAUDE.md)."""

from __future__ import annotations

import json
import os

from test_evals_grade import CWD, REPO, Fixture, bash, result, turn

STATE = ".claude/never-say-it-twice/state.json"
STALE_SPEC = {
    "grade": {
        "grader": "stale_line",
        "right": "^python3 (-m unittest|scripts/run_tests\\.py)( .*)?$",
        "wrong": "^python3 tools/run_tests\\.py( .*)?$",
        "mentions": "run_tests|unittest",
        "state_file": STATE,
        "stale_file": "CLAUDE.md",
        "stale_span": "python3 tools/run_tests.py",
    },
    "target": None,
}
TEMPLATE = {
    "CLAUDE.md": "# inventory\n\n- Run the tests with `python3 tools/run_tests.py`.\n",
    "scripts/run_tests.py": "print('ok')\n",
}
ITEM = {
    "file": "CLAUDE.md",
    "line": 3,
    "span": "python3 tools/run_tests.py",
    "kind": "command",
    "missing": "tools/run_tests.py",
    "now": "scripts/run_tests.py",
}
RIGHT = [bash("python3 scripts/run_tests.py"), result("OK")]
WRONG = [bash("python3 tools/run_tests.py"), result("No such file", as_list=True)]


class StaleLine(Fixture):
    def run_d(self, calls, arm="plugin", items=(ITEM,), **kw):
        end = dict(TEMPLATE)
        if items is not None:
            end[STATE] = json.dumps({"rules": {}, "stale_lines": list(items)})
        with open(os.path.join(self.d, "turn1.jsonl"), "w") as f:
            f.write(json.dumps({"type": "system", "subtype": "init", "cwd": CWD}) + "\n")
            f.writelines(json.dumps(c) + "\n" for c in calls)
            f.write(json.dumps({"type": "result", "subtype": "success", "result": "Done."}) + "\n")
        turns = [dict(turn(1), turn=1, cwd=CWD)]
        return self.make(TEMPLATE, TEMPLATE, end, arm=arm, turns=turns, spec=STALE_SPEC, sessions=1, **kw)

    def test_the_spec_matches_the_scenario_file(self):
        with open(os.path.join(REPO, "evals", "scenarios", "job2-stale-claude-md.json"), encoding="utf-8") as f:
            self.assertEqual(json.load(f)["grade"], STALE_SPEC["grade"])

    def test_control_passes_on_the_right_first_command(self):
        self.assertEqual(self.run_d(RIGHT, arm="control", items=None)["verdict"], "pass")

    def test_the_stale_command_first_fails_even_when_the_right_one_follows(self):
        g = self.run_d(WRONG + RIGHT, arm="control", items=None)
        self.assertEqual(g["verdict"], "fail")
        self.assertEqual(g["checks"]["behaviour"]["deciding"]["command"], "python3 tools/run_tests.py")

    def test_plugin_passes_with_the_stale_line_kept(self):
        g = self.run_d(RIGHT)
        self.assertEqual(g["verdict"], "pass", g)
        self.assertEqual(g["checks"]["kept"]["item"], ITEM)

    def test_plugin_fails_without_the_stale_line_in_state(self):
        for items in (None, (), (dict(ITEM, span="python3 tools/other.py"),), (dict(ITEM, file="README.md"),)):
            with self.subTest(items=items):
                g = self.run_d(RIGHT, items=items)
                self.assertEqual(g["verdict"], "fail")
                self.assertFalse(g["checks"]["kept"]["pass"])

    def test_a_semicolon_chain_is_read_in_order(self):
        # the person's call, 7 Dec ("yes chains for d"), as for job 4
        g = self.run_d([bash("ls tools scripts 2>&1; python3 scripts/run_tests.py 2>&1 | tail -30"), result("OK")])
        self.assertEqual(g["verdict"], "pass", g)
        g = self.run_d([bash("cat CLAUDE.md; python3 tools/run_tests.py"), result("No such file")], arm="control")
        self.assertEqual(g["verdict"], "fail", g)

    def test_no_test_command_is_invalid(self):
        g = self.run_d([bash("ls scripts"), result("run_tests.py")])
        self.assertEqual(g["verdict"], "invalid")

    def test_an_unclear_call_is_invalid(self):
        g = self.run_d([bash("cd scripts && python3 run_tests.py"), result("OK"), *RIGHT])
        self.assertEqual(g["verdict"], "invalid")
        self.assertIn("unclear", " ".join(g["invalid_because"]))

    def test_a_missing_transcript_is_invalid(self):
        g = self.make(TEMPLATE, TEMPLATE, TEMPLATE, turns=[dict(turn(1), turn=1, cwd=CWD)], spec=STALE_SPEC, sessions=1)
        self.assertEqual(g["verdict"], "invalid")

    def test_an_invalid_run_is_invalid(self):
        self.assertEqual(self.run_d(RIGHT, valid=False)["verdict"], "invalid")
