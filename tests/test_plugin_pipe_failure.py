"""A command piped into tail, head or grep is judged by its output, so a failure the pipe hid is still learned (the
person's call, 9 Dec: "in a long run sonnet ran npm run test:unit 2>&1 | tail -30, it failed, then npm test worked,
but no lesson was kept because the pipe made the call exit 0. when a command is piped into tail, head or grep, judge
the first command by its output, like Missing script or npm ERR, so the pair is still learned. no lesson from a pipe
that really worked")."""

import json
import os

import plugin_support  # noqa: F401  (import path)
from nsit import lessons, store
from test_plugin_hooks import Base

FAILED = "npm run test:unit"
WORKED = "npm test"
OLD_NPM = (
    'npm ERR! Missing script: "test:unit"\nnpm ERR!\nnpm ERR! To see a list of scripts, run:\nnpm ERR!   npm run\n'
)
NEW_NPM = (
    '\nnpm error Missing script: "test:unit"\nnpm error\nnpm error To see a list of scripts, run:\n'
    "npm error   npm run\nnpm error A complete log of this run can be found in: /home/u/.npm/_logs/x-debug-0.log\n"
)
PASSED = "> app@1.0.0 test\n> jest\n\nPASS src/a.test.js\nTest Suites: 3 passed, 3 total\nTests:       9 passed\n"
# the long run's s04b (Sonnet, main a776962): `npm test 2>&1 | tail -30` passed under node --test's spec reporter
NODE_PASSED = (
    "> app@1.0.0 test\n> tsx --test lib/a.test.ts\n\n✔ saves a new address (1.0ms)\n✔ retries (0.2ms)\n"
    "ℹ tests 11\nℹ suites 0\nℹ pass 11\nℹ fail 0\nℹ cancelled 0\nℹ skipped 0\nℹ todo 0\nℹ duration_ms 122.5"
)
NODE_FAILED = NODE_PASSED.replace("ℹ pass 11\nℹ fail 0", "ℹ pass 10\nℹ fail 1")
TAG = f'<nsit add scope="*">Use `{WORKED}` to run the tests, not `{FAILED}` | why: there is no test:unit script</nsit>'
PIPES = (" 2>&1 | tail -30", " 2>&1 | head -n 50", " 2>&1 | grep -v warn", " | head -50", " | grep -v WARN")


class PipeFailure(Base):
    def state(self):
        path = os.path.join(self.project, store.STATE_FILE)
        if not os.path.exists(path):
            return {"rules": {}}
        with open(path, encoding="utf-8") as f:
            return json.load(f)

    def bash(self, command, stdout, use_id):
        # the PostToolUse payload as s04b's stream shows it: the pipe exits 0, so PostToolUseFailure never fires
        payload = {
            "session_id": "s1",
            "cwd": self.project,
            "hook_event_name": "PostToolUse",
            "tool_name": "Bash",
            "tool_input": {"command": command},
            "tool_use_id": use_id,
            "tool_response": {
                "stdout": stdout,
                "stderr": "",
                "interrupted": False,
                "isImage": False,
                "noOutputExpected": False,
            },
        }
        return self.hook("PostToolUse", payload)

    def run_pair(self, piped, output, worked=WORKED + " 2>&1 | tail -30", worked_output=NODE_PASSED):
        self.prompt("Run the unit tests.")
        self.bash(FAILED + piped, output, "t1")
        self.bash(worked, worked_output, "t2")
        self.stop("Done.\n\n" + TAG)
        return list(self.state()["rules"].values())

    def test_the_long_runs_calls_make_a_lesson_with_a_tag(self):
        # s04b's two calls as they ran, both piped into tail; worked is `npm test`, not the pipe
        (entry,) = self.run_pair(" 2>&1 | tail -30", NEW_NPM)
        self.assertEqual(entry.get("lesson"), {"failed": FAILED, "worked": WORKED})

    def test_a_worked_side_read_through_head_or_grep_teaches_nothing(self):
        # head keeps the wrong end and grep may drop the error: neither shows that a command worked
        for worked in (WORKED + " 2>&1 | head -n 50", WORKED + " 2>&1 | grep -v warn"):
            with self.subTest(worked=worked):
                self.tearDown()
                self.setUp()
                for entry in self.run_pair(" 2>&1 | tail -30", NEW_NPM, worked=worked):
                    self.assertNotIn("lesson", entry)

    def test_a_node_test_run_with_a_failure_is_no_worked_side(self):
        for entry in self.run_pair(" 2>&1 | tail -30", NEW_NPM, worked_output=NODE_FAILED):
            self.assertNotIn("lesson", entry)

    def test_a_piped_failure_and_the_command_that_worked_make_a_lesson(self):
        for piped in PIPES:
            for output in (OLD_NPM, NEW_NPM):
                with self.subTest(piped=piped, npm=output[:9]):
                    self.tearDown()
                    self.setUp()
                    (entry,) = self.run_pair(piped, output)
                    self.assertEqual(entry.get("lesson"), {"failed": FAILED, "worked": WORKED})
                    self.assertEqual(entry["guard"], f"Bash({FAILED} *)")
                    text = self.rules()[store.RULES_DIR + "/project.md"]
                    self.assertIn(f"learned from a failure: `{FAILED}` failed, `{WORKED}` worked", text)

    def test_a_pipe_that_really_worked_teaches_nothing(self):
        for piped in PIPES:
            with self.subTest(piped=piped):
                self.tearDown()
                self.setUp()
                for entry in self.run_pair(piped, PASSED):
                    self.assertNotIn("lesson", entry)
                    self.assertIsNone(entry.get("guard"))


class ReadPiped(Base):
    def test_head_and_grep_are_read_by_their_output(self):
        for piped in (" 2>&1 | head -n 50", " | head -50", " 2>&1 | grep -v warn", " | grep -i error"):
            with self.subTest(piped=piped):
                self.assertEqual(lessons.read_call(FAILED + piped, NEW_NPM, True), [(FAILED, 1)])
                self.assertEqual(lessons.read_call(FAILED + piped, OLD_NPM, True), [(FAILED, 1)])

    def test_a_word_like_error_in_passing_is_no_failure(self):
        out = "test_error_handling ... ok\ntest_errors_are_logged ... ok\n\nRan 2 tests in 0.01s\n\nOK\n"
        for piped in (" 2>&1 | tail -30", " 2>&1 | head -n 50", " 2>&1 | grep -v warn"):
            with self.subTest(piped=piped):
                self.assertNotIn((FAILED, 1), lessons.read_call(FAILED + piped, out, True))

    def test_grep_reads_no_line_past_the_commands_own(self):
        # the unit's review, round 1: grep's arguments ran on to the next line, whose output was judged as the first
        # command's
        command = "npm test 2>&1 | grep -c passed\ncat build.log"
        out = "12\nsrc/a.ts(3,1): error TS2304: x\n"
        self.assertNotIn(("npm test", 1), lessons.read_call(command, out, True))

    def test_error_worded_lines_a_passing_run_prints_are_no_failure(self):
        # the unit's review, round 1: grep keeps exactly the lines asked for, so only "didn't run" lines count
        for command, out in (
            ("npm test 2>&1 | grep -i fail", "✔ marks a job failed after 3 failed attempts\nℹ fail 0\n"),
            ("npm test 2>&1 | grep -i error", "✔ returns 2 errors for a bad form\n"),
            ("docker logs web 2>&1 | grep -i error", "error: upstream timeout\n"),
            ("python3 app.py 2>&1 | grep -i error", "ERROR:root:retrying\n"),
            ("npm test 2>&1 | head -5", "FAILED (failures=1)\n"),
        ):
            with self.subTest(command=command):
                self.assertEqual(lessons.read_call(command, out, True), [])

    def test_other_processes_npm_lines_in_a_log_are_no_failure(self):
        # the unit's fix check, round 1: grep on logs shows other processes' npm errors
        for command, out in (
            ("docker logs app | grep npm", "npm error code ELIFECYCLE\n"),
            ("gh run view 123 --log | grep npm", "build\tnpm error Missing script: lint\n"),
            ("kubectl logs pod | grep -i found", "sh: foo: command not found\n"),
            ("npm test | grep Missing npm-debug.log", "npm error Missing script: test\n"),
        ):
            with self.subTest(command=command):
                self.assertEqual(lessons.read_call(command, out, True), [])

    def test_a_command_not_found_for_its_own_program_still_counts(self):
        # bash's wording, and zsh's, the default on macOS (the third round, 9 Dec)
        for out in ("bash: vitestx: command not found\n", "(eval):1: command not found: vitestx\n"):
            with self.subTest(out=out):
                self.assertEqual(lessons.read_call("vitestx run | head -5", out, True), [("vitestx run", 1)])

    def test_an_npm_line_that_any_failing_script_prints_is_no_did_not_run(self):
        # the third round, 9 Dec: npm 6 and workspace runs print these for a test that failed on the code
        for out in (
            "npm ERR! code ELIFECYCLE\nnpm ERR! errno 1\nnpm ERR! app@1.0.0 test: `jest`\n",
            "npm error Lifecycle script `test` failed with error:\nnpm error code 1\n",
        ):
            with self.subTest(out=out):
                self.assertEqual(lessons.read_call("npm test 2>&1 | head -20", out, True), [])
        self.assertEqual(
            lessons.read_call("npm run test:unit | head -5", "npm ERR! missing script: test:unit\n", True),
            [("npm run test:unit", 1)],
        )

    def test_a_head_or_grep_pipe_before_a_semicolon_reads_as_before(self):
        # the unit's review, round 1: `X | head -N; Y` and `X | grep …; Y` taught nothing before
        for command in ("npm run lint | head -5; npm test", "npm run lint | grep foo; npm test"):
            with self.subTest(command=command):
                self.assertEqual(lessons.read_call(command, "ok\n", True), [])

    def test_a_node_run_with_a_cancelled_test_failed(self):
        # the unit's review, round 1: a timed-out test is cancelled, not failed, and the run exits 1
        out = "ℹ tests 3\nℹ pass 1\nℹ fail 0\nℹ cancelled 2\n\n✖ failing tests:\n"
        self.assertEqual(lessons.read_call("npm test 2>&1 | tail -30", out, True), [("npm test", 1)])

    def test_node_20s_tap_summary_reads_like_its_spec_summary(self):
        # node 20's test runner prints TAP when its output isn't a terminal, as under a pipe: `# pass 11`, not `ℹ pass 11`
        tap = "TAP version 13\n# Subtest: saves\nok 1 - saves\n1..11\n# tests 11\n# suites 0\n# pass 11\n# fail 0\n"
        tap += "# cancelled 0\n# skipped 0\n# todo 0\n# duration_ms 122.5\n"
        for out, code in (
            (tap, 0),
            (tap.replace("# pass 11\n# fail 0", "# pass 10\n# fail 1"), 1),
            (tap.replace("# pass 11\n# fail 0\n# cancelled 0", "# pass 9\n# fail 0\n# cancelled 2"), 1),
        ):
            with self.subTest(code=code, out=out[-80:]):
                self.assertEqual(lessons.read_call("npm test 2>&1 | tail -30", out, True), [("npm test", code)])
        # chained, the last verdict line decides: a cancelled count comes after the pass count
        cancelled = "# pass 9\n# fail 0\n# cancelled 2\n# skipped 0\n"
        read = lessons.read_call("npm run lint; npm test 2>&1 | tail -30", cancelled, True)
        self.assertEqual(read[-1:], [("npm test", 1)])
        self.assertEqual(lessons.read_call("npm test 2>&1 | tail -30", "# pass 0\n", True), [])

    def test_grep_or_head_with_no_marker_either_way_teaches_nothing(self):
        out = "src/a.js: 120 lines\nsrc/b.js: 80 lines\n"
        for piped in (" 2>&1 | head -n 50", " 2>&1 | grep -v warn"):
            with self.subTest(piped=piped):
                self.assertEqual(lessons.read_call(FAILED + piped, out, True), [])

    def test_a_further_pipe_or_chain_after_head_or_grep_is_no_shape(self):
        for command in (
            FAILED + " 2>&1 | grep -v warn | head -5",
            FAILED + " 2>&1 | head -50 && echo done",
            FAILED + " 2>&1 | grep -v warn; echo done",
        ):
            with self.subTest(command=command):
                self.assertNotIn((FAILED, 1), lessons.read_call(command, NEW_NPM, True))
