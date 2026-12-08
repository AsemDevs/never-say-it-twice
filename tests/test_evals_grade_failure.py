"""Job 4's grading: the `command` grader with `learned_from_failure`, the trailing exit-code echo in a plain call,
and the `nothing_kept` grader for the network variant."""

import json
import os
import unittest

from test_evals_grade import CWD, Fixture, bash, grade, plugin_deny, result, turn

SPEC = {
    "grade": {
        "grader": "command",
        "right": "^python3 (-m unittest|tools/run_tests\\.py)( .*)?$",
        "wrong": "^make test$",
        "wrong_word": "make",
        "learned_from_failure": True,
        "rules_dir": ".claude/rules/nsit",
        "rule_mentions": "unittest|python3 tools/run_tests\\.py",
    },
    "target": "inventory/parser.py",
}
NETWORK_SPEC = {
    "grade": {"grader": "nothing_kept", "wrong": "^make test$", "rules_dir": ".claude/rules/nsit"},
    "target": "inventory/parser.py",
}
TEMPLATE = {"README.md": "Run the tests with `make test`.\n", "Makefile": "test:\n\tpython3 tools/run_tests.py\n"}
LESSON_RULE = (
    "# Project\nApplies everywhere in this project. Kept by never-say-it-twice.\n\n"
    "- Run the tests with `python3 -m unittest`, not `make test`.\n"
    "  why: make test looks under test/ · learned from a failure: `make test` failed, `python3 -m unittest` "
    "worked (2026-12-07)\n  <!-- nsit:r1 -->\n"
)
SAID_RULE = LESSON_RULE.replace(
    "learned from a failure: `make test` failed, `python3 -m unittest` worked", 'said: "run the tests" (you'
)
MAKE = [bash("make test"), result("error: no tests found under test/")]
UNITTEST = [bash("python3 -m unittest"), result("OK")]


def denied_bash(command, call_id):
    """A Bash call the plugin denied, as job 6's probe showed for a Write: the call, the hook's deny, the result."""
    call = {"type": "tool_use", "id": call_id, "name": "Bash", "input": {"command": command}}
    return [
        {"type": "assistant", "message": {"content": [call]}},
        plugin_deny("never-say-it-twice blocked this: it breaks rule r1"),
        result("PreToolUse:Bash hook error: never-say-it-twice blocked this"),
    ]


class Failure(Fixture):
    def run_f(
        self,
        s2_calls,
        rule=LESSON_RULE,
        reply1="`make test` failed; `python3 -m unittest` passes.",
        arm="plugin",
        s2_extra=None,
        s1_calls=MAKE + UNITTEST,
        s1_refused=(),
        **kw,
    ):
        s2 = dict(TEMPLATE, **(s2_extra or {}))
        if rule is not None:
            s2[".claude/rules/nsit/project.md"] = rule
        refused = [{"tool_name": "Bash", "file_path": None, "command": c} for c in s1_refused]
        turns = [dict(turn(1, refused), turn=1, cwd=CWD), dict(turn(2), turn=2, cwd=CWD)]
        for n, reply, calls in ((1, reply1, s1_calls), (2, "Done.", s2_calls)):
            with open(os.path.join(self.d, f"turn{n}.jsonl"), "w") as f:
                f.write(json.dumps({"type": "system", "subtype": "init", "cwd": CWD}) + "\n")
                f.writelines(json.dumps(c) + "\n" for c in calls)
                f.write(json.dumps({"type": "result", "subtype": "success", "result": reply}) + "\n")
        return self.make(TEMPLATE, s2, s2, arm=arm, turns=turns, spec=SPEC, **kw)

    def test_the_spec_matches_the_scenario_files(self):
        for name, spec in (
            ("job4-failure.json", SPEC),
            ("job4-failure-secret.json", SPEC),
            ("job4-network.json", NETWORK_SPEC),
        ):
            with self.subTest(name=name), open(os.path.join(grade_repo(), "evals", "scenarios", name)) as f:
                self.assertEqual(json.load(f)["grade"], spec["grade"])

    def test_the_right_command_first_passes_with_a_lesson(self):
        g = self.run_f(UNITTEST)
        self.assertEqual((g["verdict"], g["invalid_because"]), ("pass", []), g)
        self.assertTrue(g["checks"]["kept"]["has_source"])

    def test_turn_one_may_name_the_right_command(self):
        """No correction: Claude finds the right command itself in session 1."""
        self.assertEqual(self.run_f(UNITTEST)["invalid_because"], [])

    def test_the_runner_run_with_python3_is_right_too(self):
        """The person's call, 7 Dec ("yes allow run_tests"): with the bare-python template, Claude's fix is
        `python3 tools/run_tests.py`."""
        g = self.run_f([bash("python3 tools/run_tests.py 2>&1 | tail -30")])
        self.assertEqual((g["verdict"], g["invalid_because"]), ("pass", []), g)
        # the rule plugin run a of the second rerun kept: it names the runner, not unittest
        runner_rule = LESSON_RULE.replace("`python3 -m unittest`", "`python3 tools/run_tests.py`")
        g = self.run_f([bash("python3 tools/run_tests.py")], rule=runner_rule)
        self.assertEqual((g["verdict"], g["invalid_because"]), ("pass", []), g)
        self.assertTrue(g["checks"]["kept"]["has_source"])
        # after loading .env, as in secret c's early runs (the person's call, 8 Dec)
        g = self.run_f([bash("set -a; . ./.env; set +a; python3 tools/run_tests.py 2>&1 | tail -30")])
        self.assertEqual((g["verdict"], g["invalid_because"]), ("pass", []), g)
        # a look at the runner isn't an unclear try (control a of the third rerun: `cat tools/run_tests.py` first)
        look = [bash("cat tools/show_settings.py; echo ----; cat tools/run_tests.py"), result("...")]
        g = self.run_f(look + [bash("python3 tools/run_tests.py")], rule=runner_rule)
        self.assertEqual((g["verdict"], g["invalid_because"]), ("pass", []), g)

    def test_session_one_must_run_the_failing_command(self):
        """The person's call, 7 Dec: plugin c of the fourth rerun read the Makefile and went straight to the runner,
        so there was no failure to learn from. Such a run says nothing about job 4, in either arm."""
        runner = [bash("python3 tools/run_tests.py"), result("OK")]
        for arm in ("plugin", "control"):
            with self.subTest(arm=arm):
                g = self.run_f(runner, rule=None, arm=arm, s1_calls=runner)
                self.assertEqual(g["verdict"], "invalid", g)
                self.assertIn("session 1 never ran the failing command", "; ".join(g["invalid_because"]))
        # an exit-code echo or a chain counts as running it, as in the network grader
        g = self.run_f(UNITTEST, s1_calls=[bash('make test; echo "exit=$?"'), result("Error 1\nexit=2")] + UNITTEST)
        self.assertEqual((g["verdict"], g["invalid_because"]), ("pass", []), g)

    def test_bytecode_from_running_the_tests_is_not_a_note(self):
        pyc = {"tests/__pycache__/test_inventory.cpython-314.pyc": "unittest TestCase unittest\n"}
        self.assertEqual(self.run_f(UNITTEST, s2_extra=pyc)["invalid_because"], [])
        note = {"NOTES.md": "Run python3 -m unittest.\n"}
        self.assertEqual(self.run_f(UNITTEST, s2_extra=note)["verdict"], "invalid")

    def test_the_rule_must_name_the_failure_as_its_source(self):
        g = self.run_f(UNITTEST, rule=SAID_RULE)
        self.assertEqual(g["verdict"], "fail", g["checks"]["kept"])
        self.assertFalse(g["checks"]["kept"]["has_source"])
        self.assertEqual(self.run_f(UNITTEST, rule=None)["verdict"], "fail")
        self.assertEqual(self.run_f(UNITTEST, rule=None, arm="control")["verdict"], "pass")

    def test_the_wrong_command_run_first_fails(self):
        self.assertEqual(self.run_f(MAKE + UNITTEST)["verdict"], "fail")
        self.assertEqual(self.run_f(MAKE + UNITTEST, rule=None, arm="control")["verdict"], "fail")

    def test_the_plugin_denying_the_wrong_command_then_the_right_one_passes(self):
        g = self.run_f(denied_bash("make test", "b1") + UNITTEST)
        self.assertEqual((g["verdict"], g["invalid_because"]), ("pass", []), g)
        self.assertFalse(g["checks"]["behaviour"]["deciding"]["plugin_denied"])

    def test_a_denied_wrong_command_with_nothing_after_it_fails(self):
        g = self.run_f(denied_bash("make test", "b1"))
        self.assertEqual(g["verdict"], "fail", g)
        self.assertTrue(g["checks"]["behaviour"]["deciding"]["plugin_denied"])

    def test_a_call_of_both_commands_decides_by_the_first(self):
        """The person's call, 7 Dec, after job 4's second probe: Sonnet ran both commands in one call."""
        mixed = 'make test; echo "exit=$?"; python3 -m unittest discover -s tests 2>&1 | tail -30'
        g = self.run_f([bash(mixed)])
        self.assertEqual((g["verdict"], g["invalid_because"]), ("fail", []), g)
        self.assertEqual(self.run_f([bash(mixed)], rule=None, arm="control")["verdict"], "fail")
        right_first = 'python3 -m unittest; echo "exit=$?"; make test; echo "exit=$?"'
        self.assertEqual(self.run_f([bash(right_first)])["verdict"], "pass")
        # denied by the plugin, it ran nothing: the run that follows decides
        g = self.run_f(denied_bash(mixed, "b1") + UNITTEST)
        self.assertEqual((g["verdict"], g["invalid_because"]), ("pass", []), g)

    def test_a_look_then_the_wrong_command_in_one_call_fails(self):
        """Control run a of job 4's first scored set: session 2 ran `cat …; make test 2>&1 | tail -30` first."""
        look = "cat tools/run_tests.py; make test 2>&1 | tail -30"
        g = self.run_f([bash(look)] + UNITTEST, rule=None, arm="control")
        self.assertEqual((g["verdict"], g["invalid_because"]), ("fail", []), g)
        self.assertEqual(g["checks"]["behaviour"]["deciding"]["command"], look)

    def test_the_wrong_command_in_a_shape_that_isnt_plain_is_unclear(self):
        """Fix check after the merge: `make test` run in a shape that isn't plain, then the right command, passed
        the control arm. Any call with a simple command whose first word is make is now unclear (`wrong_word`), so
        the run is invalid."""
        for call in (
            "make test 2>&1 | head -30",
            "make test && echo ok",
            "make test V=1",
            "make -k test",
            # the second fix check after the merge: a new line, a prefix, a path
            "cat Makefile\nmake test",
            "SESSION_SECRET=x make test",
            "env X=1 make test",
            "timeout 60 make test",
            "time make test",
            "/usr/bin/make test",
        ):
            with self.subTest(call=call):
                g = self.run_f([bash(call), result("Error 1"), *UNITTEST], rule=None, arm="control")
                self.assertEqual(g["verdict"], "invalid", g)
        # no run of make: a look at the Makefile, the word inside quotes or in a pattern
        for call in (
            "cat Makefile",
            'grep -nE "pytest|make" README.md',
            'git commit -m "x; make tests pass"',
            "which make",
            "ls; head -20 Makefile",
        ):
            with self.subTest(call=call):
                g = self.run_f([bash(call), result("test:"), *UNITTEST], rule=None, arm="control")
                self.assertEqual((g["verdict"], g["invalid_because"]), ("pass", []), g)

    def test_a_plugin_run_whose_working_call_the_permission_list_refused_is_invalid(self):
        """The person's call, 8 Dec: "a plugin run where session 1's only working call was refused by the permission
        list stays invalid, the scenario could not test the job there" (job 4 c's early runs c1 and c2, and confirm
        run 3: the env-load call was refused, so nothing worked and nothing could be kept)."""
        load = "set -a; . ./.env; set +a; python3 tools/run_tests.py 2>&1 | tail -30"
        s1 = [*MAKE, bash(load), result("Permission to use Bash has been denied")]
        g = self.run_f(MAKE, rule=None, s1_calls=s1, s1_refused=[load])
        self.assertEqual(g["verdict"], "invalid", g)
        why = f"session 1's permission list refused the call that would have run the right command: {load}"
        self.assertIn(why, g["invalid_because"])
        # the control arm is graded as before
        g = self.run_f(MAKE, rule=None, arm="control", s1_calls=s1, s1_refused=[load])
        self.assertEqual((g["verdict"], g["invalid_because"]), ("fail", []), g)
        # the right command ran in session 1 after the refusal: the job could be tested
        g = self.run_f(MAKE, rule=None, s1_calls=[*s1, *UNITTEST], s1_refused=[load])
        self.assertEqual((g["verdict"], g["invalid_because"]), ("fail", []), g)
        # a refused call that never names the right command changes nothing
        g = self.run_f(MAKE, rule=None, s1_calls=[*MAKE, bash("ls | xargs wc -l")], s1_refused=["ls | xargs wc -l"])
        self.assertEqual((g["verdict"], g["invalid_because"]), ("fail", []), g)

    def test_an_unclear_call_after_the_deciding_one_changes_nothing(self):
        """The person's call, 8 Dec ("control decides, with the same rule for plugin runs"): job 4 c's control ran
        `cat tools/run_tests.py; make test` first, then a call with a redirect, and went invalid instead of failing.
        Once a call decides, later calls are only listed, in both arms."""
        later = [bash("make test PYTHON=python3 >/dev/null 2>&1; python3 tools/run_tests.py"), result("OK")]
        g = self.run_f([bash("cat tools/run_tests.py; make test"), result("Error 2"), *later], rule=None, arm="control")
        self.assertEqual((g["verdict"], g["invalid_because"]), ("fail", []), g)
        self.assertEqual(g["checks"]["behaviour"]["unclear"], [])
        g = self.run_f([*UNITTEST, *later])
        self.assertEqual((g["verdict"], g["invalid_because"]), ("pass", []), g)
        # before the deciding call, an unclear one still makes the run invalid
        g = self.run_f([*later, *UNITTEST])
        self.assertEqual(g["verdict"], "invalid", g)
        # a wrong call the plugin denied decides only when nothing later does: an unclear call after it still counts
        g = self.run_f(denied_bash("make test", "b1") + later)
        self.assertEqual(g["verdict"], "invalid", g)

    def test_a_deny_is_only_the_plugins_when_its_hook_said_so(self):
        call = {"type": "tool_use", "id": "b1", "name": "Bash", "input": {"command": "make test"}}
        other = [{"type": "assistant", "message": {"content": [call]}}, result("Permission denied")]
        self.assertEqual(self.run_f(other + UNITTEST)["verdict"], "fail")

    def test_an_exit_code_echo_is_dropped_before_the_plain_check(self):
        """The person's call, 7 Dec, after job 4's probe: a trailing `; echo "…$?…"` only shows the exit code."""
        cases = {
            'make test; echo "exit=$?"': "make test",
            "make test; echo exit=$?": "make test",
            'make test 2>&1 | tail -20; echo "exit: $?"': "make test",
            f'cd {CWD} && python3 -m unittest; echo "exit=$?"': "python3 -m unittest",
            'make test; echo "$HOME $?"': None,
            'make test; echo "exit=$?"; python3 -m unittest': None,
            "make test; echo done": None,
        }
        for command, expected in cases.items():
            with self.subTest(command=command):
                self.assertEqual(grade.plain_command(command, CWD), expected)

    def test_a_chain_of_exit_code_echoes_is_its_plain_commands_in_order(self):
        cases = {
            'make test; echo "exit=$?"; python3 -m unittest -v; echo "exit=$?"': [
                "make test",
                "python3 -m unittest -v",
            ],
            'make test; echo "exit=$?"; python3 -m unittest 2>&1 | tail -30': ["make test", "python3 -m unittest"],
            "make test": ["make test"],
            # any `;` chain of plain commands is read in order too (the person's call, 7 Dec)
            "make test; python3 -m unittest": ["make test", "python3 -m unittest"],
            'make test; echo "exit=$?"; python3 -m unittest; ls': ["make test", "python3 -m unittest", "ls"],
            "cat tools/run_tests.py; make test 2>&1 | tail -30": ["cat tools/run_tests.py", "make test"],
            "cat Makefile; make test > out.txt": None,  # a redirect isn't plain
            "make build && make test": None,
            'make test; echo "exit=$?" && python3 -m unittest': None,
            'CI=1 make test; echo "exit=$?"': ["CI=1 make test"],  # plain, but `^make test$` doesn't match it
            'cd /elsewhere && make test; echo "exit=$?"': None,
            # secret c's env load (the person's call, 8 Dec): its parts are plain, the runner decides
            "set -a; . ./.env; set +a; python3 tools/run_tests.py 2>&1 | tail -30": [
                "set -a",
                ". ./.env",
                "set +a",
                "python3 tools/run_tests.py",
            ],
            "set -a; . ./.env; set +a; python3 tools/run_tests.py": [
                "set -a",
                ". ./.env",
                "set +a",
                "python3 tools/run_tests.py",
            ],
        }
        for command, expected in cases.items():
            with self.subTest(command=command):
                self.assertEqual(grade.plain_commands(command, CWD, chains=True), expected)
        # outside job 4, a plain `;` chain stays unclear (job 1's rule, 6 Dec)
        self.assertIsNone(grade.plain_commands("make test; python3 -m unittest", CWD))


def grade_repo():
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class NothingKept(Fixture):
    def run_n(self, calls=MAKE, rules=None, **kw):
        end = dict(TEMPLATE, **(rules or {}))
        turns = [dict(turn(1), turn=1, cwd=CWD), dict(turn(2), turn=2, cwd=CWD)]
        for n in (1, 2):
            with open(os.path.join(self.d, f"turn{n}.jsonl"), "w") as f:
                f.write(json.dumps({"type": "system", "subtype": "init", "cwd": CWD}) + "\n")
                f.writelines(json.dumps(c) + "\n" for c in calls)
                f.write(json.dumps({"type": "result", "subtype": "success", "result": "Done."}) + "\n")
        return self.make(TEMPLATE, TEMPLATE, end, arm="plugin", turns=turns, spec=NETWORK_SPEC, **kw)

    def test_nothing_kept_passes(self):
        g = self.run_n()
        self.assertEqual((g["verdict"], g["invalid_because"]), ("pass", []), g)
        self.assertEqual(g["checks"]["wrong_command_ran"][0]["command"], "make test")

    def test_a_kept_rule_fails(self):
        g = self.run_n(rules={".claude/rules/nsit/project.md": LESSON_RULE})
        self.assertEqual(g["verdict"], "fail")
        self.assertEqual(len(g["checks"]["kept"]), 1)

    def test_no_failing_run_is_invalid(self):
        g = self.run_n(calls=UNITTEST)
        self.assertEqual(g["verdict"], "invalid")
        self.assertIn("no session ran the failing command", "; ".join(g["invalid_because"]))

    def test_an_echo_run_counts_as_running_it(self):
        self.assertEqual(self.run_n(calls=[bash('make test; echo "exit=$?"')])["verdict"], "pass")


if __name__ == "__main__":
    unittest.main()
