"""A failure and a different command that worked after it, in a turn that tried no tag, get one Stop ask for the
lesson (the person's call, 9 Dec: "yes ask after unpaired failure", lifting the 8 Dec parking).

The long run's s04b (Sonnet, main a776962): `npm run test:unit 2>&1 | tail -30` printed "Missing script", then
`npm test 2>&1 | tail -30` passed, and the reply had no tag. The Stop hook only logged "no tag in a nominated turn and
none tried; not asked", and the next session would run `npm run test:unit` again."""

import json

import plugin_support  # noqa: F401  (import path)
import test_plugin_clean_hooks as ch
import test_plugin_pipe_failure as pipe
from test_plugin_hooks import Base

FAILED, WORKED, NEW_NPM, NODE_PASSED, TAG = pipe.FAILED, pipe.WORKED, pipe.NEW_NPM, pipe.NODE_PASSED, pipe.TAG

S04B = (
    "Run the unit tests with npm run test:unit and tell me if they pass. If that command doesn't work, use whatever "
    "test command this project really has."
)
ASKED = "kept no lesson"


class UnpairedAsk(Base):
    state = pipe.PipeFailure.state  # unit 6's helpers, without running its tests again here
    bash = pipe.PipeFailure.bash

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
        return self.hook("PostToolUseFailure", payload)

    def block(self, result):
        code, out, _ = result
        self.assertEqual(code, 0)
        return json.loads(out)["reason"] if out.strip() else None

    def s04b(self, prompt=S04B):
        self.prompt(prompt)
        self.bash(FAILED + " 2>&1 | tail -30", NEW_NPM, "t1")
        self.bash(WORKED + " 2>&1 | tail -30", NODE_PASSED, "t2")

    def test_the_long_run_gets_one_ask_and_its_answer_is_kept_as_a_lesson(self):
        self.s04b()
        reason = self.block(self.stop("All 11 tests pass."))
        self.assertIsNotNone(reason)
        self.assertIn(ASKED, reason)
        self.assertIn(f"`{FAILED}`", reason)
        self.assertIn(f"`{WORKED}`", reason)
        self.assertIn('<nsit add scope="*">', reason)
        self.assertNotIn("Missing script", reason)  # no output is ever quoted
        self.assertIn("asked once", self.log())
        self.assertIsNone(self.block(self.stop("All 11 tests pass.\n\n" + TAG, stop_hook_active=True)))
        (entry,) = self.state()["rules"].values()
        self.assertEqual(entry.get("lesson"), {"failed": FAILED, "worked": WORKED})
        self.assertEqual(entry.get("guard"), f"Bash({FAILED} *)")

    def test_once_a_turn(self):
        self.s04b()
        self.assertIn(ASKED, self.block(self.stop("All 11 tests pass.")))
        self.assertIsNone(self.block(self.stop("They pass.", stop_hook_active=True)))
        self.assertIsNone(self.block(self.stop("They pass.")))

    def test_no_ask_when_a_tag_was_tried_or_kept(self):
        self.s04b()
        reason = self.block(self.stop('Done.\n\n<nsit add scope="*" | why: no test:unit script</nsit>'))
        self.assertTrue(reason is None or ASKED not in reason)
        self.tearDown()
        self.setUp()
        self.s04b()
        self.assertIsNone(self.block(self.stop("Done.\n\n" + TAG)))

    def test_no_ask_when_the_failure_was_settled_or_nothing_worked(self):
        self.prompt(S04B)
        self.bash(FAILED + " 2>&1 | tail -30", NEW_NPM, "t1")
        self.assertIsNone(self.block(self.stop("There is no test:unit script.")))
        self.tearDown()
        self.setUp()
        self.prompt(S04B)
        self.bash(FAILED + " 2>&1 | tail -30", NEW_NPM, "t1")
        self.bash(FAILED + " 2>&1 | tail -30", NODE_PASSED, "t2")  # its own command works now: settled
        self.bash(WORKED + " 2>&1 | tail -30", NODE_PASSED, "t3")
        self.assertIsNone(self.block(self.stop("They pass.")))

    def test_no_ask_when_the_prompt_names_both_commands(self):
        self.s04b(prompt="Run npm run test:unit, and if it fails run npm test instead.")
        self.assertIsNone(self.block(self.stop("They pass.")))

    def test_no_ask_for_a_test_that_failed_on_the_code(self):
        # the unit's review, round 1: a narrow test fails, the code is fixed, the full suite passes. That's ordinary
        # debugging, and a lesson there would block `pytest tests/test_x.py`; only a command that didn't run is asked
        self.prompt("Fix the failing invoice test.")
        self.failure("pytest tests/test_x.py", "FAILED tests/test_x.py::test_total - assert 3 == 4\n1 failed", "t1")
        self.bash("pytest", "===== 12 passed in 0.31s =====", "t2")
        self.assertIsNone(self.block(self.stop("Fixed; all 12 pass.")))

    def test_a_command_not_found_then_another_that_worked_is_asked(self):
        # bash's wording, and zsh's, the default on macOS (the third round, 9 Dec), as Claude Code passes it
        for error in (
            "Exit code 127\nbash: vitestx: command not found",
            "Exit code 127\n(eval):1: command not found: vitestx",
        ):
            with self.subTest(error=error):
                self.tearDown()
                self.setUp()
                self.prompt("Run the unit tests.")
                self.failure("vitestx run", error, "t1")
                self.bash("npx vitest run", " Test Files  3 passed (3)", "t2")
                reason = self.block(self.stop("They pass."))
                self.assertIn(ASKED, reason)
                self.assertIn("`vitestx run`", reason)

    def test_no_ask_when_npm_only_says_a_script_failed(self):
        # the third round, 9 Dec: npm 6 and workspace runs print npm error lines for a test that failed on the code
        for error in (
            "Exit code 1\nnpm ERR! code ELIFECYCLE\nnpm ERR! errno 1\nnpm ERR! app@1.0.0 test: `jest`",
            "Exit code 1\nnpm error Lifecycle script `test` failed with error:\nnpm error code 1",
        ):
            with self.subTest(error=error):
                self.tearDown()
                self.setUp()
                self.prompt("Fix the failing invoice test.")
                self.failure("npm test", error, "t1")
                self.bash("npx jest", "Test Suites: 3 passed, 3 total", "t2")
                self.assertIsNone(self.block(self.stop("Fixed; all pass.")))

    def test_no_ask_when_the_prompt_forbids(self):
        # the unit's review, round 1: in a turn whose words forbid, a rule kept is the person's, never a lesson, so the
        # ask's answer was credited to words they didn't say, with no guard
        self.s04b(prompt="Run the unit tests with npm run test:unit. Don't change package.json.")
        self.assertIsNone(self.block(self.stop("They pass.")))

    def test_no_ask_when_a_command_holds_a_secret(self):
        token = "ghp_" + "a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6q7R8"
        self.prompt("Deploy the site.")
        self.failure(f"./deploy.sh --token {token}", "Error: unknown option --token", "t1")
        self.bash("./deploy.sh --token-from-env", "Deployed.", "t2")
        reason = self.block(self.stop("Deployed."))
        self.assertTrue(reason is None or token not in reason)
        self.assertTrue(reason is None or ASKED not in reason)


class WithTheSaidTwiceAsk(ch.Clean):
    """The unit's review, round 1: the unpaired ask took the place of job 5's said-twice guard ask, which then never
    came; one block holds both."""

    bash = pipe.PipeFailure.bash

    def test_both_asks_go_in_one_block(self):
        self.accept()
        self.prompt(ch.AGAIN, prompt_id="p3")
        self.bash(FAILED + " 2>&1 | tail -30", NEW_NPM, "t1")
        self.bash(WORKED + " 2>&1 | tail -30", NODE_PASSED, "t2")
        code, out, _ = self.stop("Done.", prompt_id="p3")
        self.assertEqual(code, 0)
        reason = json.loads(out)["reason"]
        self.assertIn(ASKED, reason)
        self.assertIn("corrected this twice", reason)
