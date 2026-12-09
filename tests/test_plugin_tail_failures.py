"""Failure lines a pipe to tail hid, so nothing was learned (the person's call, 9 Dec: "under a pipe to tail, these
failures aren't seen, so nothing is learned: make's No rule to make target, No module named pytest, and zsh's command
not found: python. add them to the failed output patterns, failing test from each first. also check cd svc && make
test is read once your folder fix is in")."""

import json

import plugin_support  # noqa: F401  (import path)
import test_plugin_pipe_failure as pipe
from nsit import lessons
from test_plugin_hooks import Base

MADE = "make: *** [test] Error 2\n"


class TailFailures(Base):
    def assertFailed(self, command, output):
        kept = command.split(" 2>&1")[0]
        self.assertEqual(lessons.read_call(command, output, True), [(kept, 1)])

    def test_makes_no_rule_to_make_target(self):
        self.assertFailed("make test 2>&1 | tail -20", "make: *** No rule to make target 'test'.  Stop.\n")
        self.assertFailed("make check 2>&1 | tail -5", "make[1]: *** No rule to make target 'lint', needed by 'check'.  Stop.\n")  # fmt: skip
        older_make = "make: *** No rule to make target `test'.  Stop.\n"
        self.assertFailed("make test 2>&1 | tail -20", older_make)

    def test_no_module_named_pytest(self):
        self.assertFailed("python3 -m pytest -q 2>&1 | tail -20", "/usr/bin/python3: No module named pytest\n")
        self.assertFailed("python -m pytest 2>&1 | tail -20", "/opt/homebrew/bin/python: No module named pytest\n")
        imported = "ModuleNotFoundError: No module named 'pytest'\n"
        self.assertFailed("python3 tools/run_tests.py 2>&1 | tail -1", imported)

    def test_zshs_command_not_found(self):
        self.assertFailed("python tools/run_tests.py 2>&1 | tail -20", "(eval):1: command not found: python\n")
        self.assertFailed("python tools/run_tests.py 2>&1 | tail -20", "zsh: command not found: python\n")
        self.assertFailed("make test 2>&1 | tail -20", "zsh:1: command not found: python\n")

    def test_a_passing_run_still_reads_as_worked(self):
        self.assertEqual(lessons.read_call("make test 2>&1 | tail -5", "Ran 5 tests\n\nOK\n", True), [("make test", 0)])


class CdSvc(Base):
    """`cd svc && make test` is read, with its folder (the folder fix)."""

    state = pipe.PipeFailure.state
    bash = pipe.PipeFailure.bash

    def test_the_reader(self):
        self.assertEqual(lessons.read_call("cd svc && make test 2>&1 | tail -20", MADE, True), [("make test", 1)])
        self.assertEqual(lessons.read_call("cd svc && make test", "Ran 5 tests\n\nOK\n", True), [("make test", 0)])
        self.assertEqual(lessons.folder("cd svc && make test", self.project, self.project), "svc")

    def failure(self, command, error, use_id):
        payload = {
            "session_id": "s1",
            "cwd": self.project,
            "hook_event_name": "PostToolUseFailure",
            "tool_name": "Bash",
            "tool_input": {"command": command},
            "tool_use_id": use_id,
            "error": error,
        }
        code, _, _ = self.hook("PostToolUseFailure", payload)
        self.assertEqual(code, 0)

    def test_a_plain_failing_call_is_read_from_the_error_text(self):
        # the failure hook's error text holds the call's output: a failure line there, and no cd error, makes it the
        # command's own
        self.assertEqual(lessons.read_call("cd svc && make test", "Exit code 2\n" + MADE, False), [("make test", 1)])
        self.prompt("Run the tests.", prompt_id="p1")
        self.failure("cd svc && make test", "Exit code 2\nmake: *** No rule to make target 'test'.  Stop.", "t1")
        code, out, _ = self.bash("cd svc && make check", "Ran 5 tests\n\nOK\n", "t2")
        self.assertEqual(code, 0)
        self.assertIn(
            "`make test` failed earlier in this turn", json.loads(out)["hookSpecificOutput"]["additionalContext"]
        )

    def test_a_plain_failure_after_a_cd_that_failed_or_with_no_failure_line_is_not(self):
        for error in (
            "Exit code 1\n(eval):cd:1: no such file or directory: svc",
            "Exit code 1\nbash: line 1: cd: svc: No such file or directory",
            "Exit code 2",  # no line says the command's own
        ):
            with self.subTest(error=error):
                self.assertEqual(lessons.read_call("cd svc && make test", error, False), [])
        # with no output read, as before
        self.assertEqual(lessons.read_call("cd svc && make test", "", False), [])

    def test_its_lesson_names_svc(self):
        self.prompt("Run the tests.", prompt_id="p1")
        self.bash("cd svc && make test 2>&1 | tail -20", "make: *** No rule to make target 'test'.  Stop.\n", "t1")
        code, out, _ = self.bash("cd svc && make check 2>&1 | tail -20", "Ran 5 tests\n\nOK\n", "t2")
        self.assertEqual(code, 0)
        self.assertIn("`make test`", json.loads(out)["hookSpecificOutput"]["additionalContext"])
        tag = '<nsit add scope="*">Use `make check` to run the tests, not `make test` | why: no test target</nsit>'
        self.stop("The tests pass.\n\n" + tag, prompt_id="p1")
        ((_, entry),) = self.state()["rules"].items()
        self.assertEqual(
            entry.get("lesson"), {"failed": "make test", "worked": "make check", "failed_in": "svc", "worked_in": "svc"}
        )
