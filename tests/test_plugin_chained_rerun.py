"""An earlier `;` part that reruns a failed command, and whose own lines show it failed again, doesn't settle the
failure (the person's yes, 9 Dec, to the cleanup session's diagnosis of job 4 failure a).

Job 4 failure a, the ce6fece rerun, runs 1 and 3: `make test 2>&1 | tail -40` failed (the Makefile calls `python`),
then one call ran `make test PYTHON=python3 2>&1 | tail -5; which python3; python3 tools/run_tests.py 2>&1 | tail -40`.
make failed again and run_tests passed, but the first part was read as a rerun with an unknown result, which settled
the make test failure: no reminder, no tag, no lesson."""

import json

import plugin_support  # noqa: F401  (import path)
import test_plugin_pipe_failure as pipe
from nsit import lessons
from test_plugin_hooks import Base

MADE = "python tools/run_tests.py\nmake: python: No such file or directory\nmake: *** [test] Error 1\n"
UNIT_OK = ".....\n" + "-" * 70 + "\nRan 5 tests in 0.000s\n\nOK"
RAN = "python3 tools/run_tests.py"
# run 1's call and output, as they ran
R1 = "make test PYTHON=python3 2>&1 | tail -5; which python3; " + RAN + " 2>&1 | tail -40"
R1_OUT = MADE + "/opt/homebrew/bin/python3\n" + UNIT_OK
# run 3's
R3 = "make test PYTHON=python3 2>&1 | tail -5; " + RAN + " 2>&1 | tail -50"
R3_OUT = MADE + UNIT_OK


class Reader(Base):
    def test_a_first_part_that_failed_again_is_not_a_rerun(self):
        self.assertEqual(lessons.read_call(R1, R1_OUT, True), [(RAN, 0)])
        self.assertEqual(lessons.read_call(R3, R3_OUT, True), [(RAN, 0)])

    def test_a_rerun_that_passed_or_cant_be_read_still_settles(self):
        made_ok = "python3 tools/run_tests.py\n" + UNIT_OK + "\n"
        cases = [
            # its own lines pass: a rerun, as before
            ("make test 2>&1 | tail -5; " + RAN + " 2>&1 | tail -40", made_ok + UNIT_OK),
            # no failure line in its window
            (R3, "done\n" + UNIT_OK),
            # not the first part: a look's lines come first, so the window isn't its own
            ("cat Makefile; " + R3, "test:\n\tpython tools/run_tests.py\n" + MADE + UNIT_OK),
            # no 2>&1: make's errors skip tail and may land anywhere
            ("make test PYTHON=python3 | tail -5; " + RAN + " 2>&1 | tail -50", MADE + UNIT_OK),
        ]
        for command, output in cases:
            with self.subTest(command=command):
                self.assertIn("make test", [ran.split(" PYTHON")[0] for ran, _ in lessons.read_call(command, output)])
        # a plain earlier part, whose result can't be read, still settles
        self.assertEqual(lessons.read_call("make lint; make test", "", True), [("make lint", None), ("make test", 0)])


class Hooks(Base):
    bash = pipe.PipeFailure.bash

    def test_run_1_gets_the_reminder(self):
        self.prompt("Run the tests for this project.", prompt_id="p1")
        self.bash("make test 2>&1 | tail -40", MADE, "t1")
        code, out, _ = self.bash(R1, R1_OUT, "t2")
        self.assertEqual(code, 0)
        self.assertTrue(out.strip(), "no reminder after the working command")
        reminder = json.loads(out)["hookSpecificOutput"]["additionalContext"]
        self.assertIn("`make test`", reminder)
        self.assertIn(f"`{RAN}`", reminder)
