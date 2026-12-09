"""A command that failed or didn't run, in a turn that ended with no tag, pairs with a different command that works
in the next turn of the same session (the person's call, 9 Dec: "when a turn ends with a command that didn't run or
failed and no tag, and the next turn in the same session runs a different command that works, keep the pair or ask
once like the unpaired ask. a plain yes from me in between still counts").

The live run on the shipped build: turn 1, "Run the unit tests for me: npm run test:unit." Claude ran
`npm run test:unit 2>&1 | tail -60`, got Missing script, read package.json and ended with "do you want me to run npm
test instead?", no tag. The person said yes, and `npm test` passed. Nothing was kept, and the next session ran
`npm run test:unit` again."""

import json

import plugin_support  # noqa: F401  (import path)
import test_plugin_pipe_failure as pipe
from nsit import lessons
from test_plugin_hooks import Base

FAILED, WORKED, NEW_NPM, NODE_PASSED, TAG = pipe.FAILED, pipe.WORKED, pipe.NEW_NPM, pipe.NODE_PASSED, pipe.TAG
OLD_NPM = pipe.OLD_NPM
TURN1 = "Run the unit tests for me: npm run test:unit."
ASKS = "There's no test:unit script in package.json; the test script is `test`. Do you want me to run npm test instead?"
ASKED = "kept no lesson"
# the second live run's failing call, as it ran
SECOND_RUN_CALL = FAILED + " 2>&1 | tail -40; grep -A15 '\"scripts\"' package.json"
SCRIPTS = '  "scripts": {\n    "test": "tsx --test lib/*.test.ts",\n    "build": "next build"\n  },\n'


class ThenLooks(Base):
    """A call that looks at something after a `;` is read for "didn't run" only (lessons._then_looks)."""

    def test_the_second_live_runs_call_reads_as_not_run(self):
        self.assertEqual(lessons.read_call(SECOND_RUN_CALL, NEW_NPM + SCRIPTS, True), [(FAILED, 1)])
        self.assertEqual(lessons.read_call(FAILED + "; cat package.json", OLD_NPM, True), [(FAILED, 1)])

    def test_a_passing_run_before_a_look_reads_as_nothing(self):
        passed = WORKED + " 2>&1 | tail -40; grep -A15 '\"scripts\"' package.json"
        self.assertEqual(lessons.read_call(passed, NODE_PASSED + SCRIPTS, True), [])

    def test_only_a_look_after_the_semicolon_and_no_quote_before_it(self):
        for command in (
            FAILED + " 2>&1 | tail -40; npm test",  # not a look
            FAILED + ' 2>&1 | tail -40; grep "$(cat x)" package.json',  # the shell expands inside
            FAILED + " 2>&1 | tail -40; grep 'a package.json",  # an unclosed quote
            "cd app && " + FAILED + " 2>&1 | tail -40; ls",  # the cd may be what failed
            "echo 'x'; " + FAILED + "; ls",  # a quote before the first `;`
        ):
            with self.subTest(command=command):
                self.assertNotIn((FAILED, 1), lessons.read_call(command, NEW_NPM, True))

    def test_a_log_a_look_prints_is_not_the_commands_own_line(self):
        # fix round 2, the unit's fix check: the look's lines may be a log's, with other runs' errors
        build = "> app@1.0.0 build\n> next build\n\nCompiled successfully\n"
        for command, out in (
            ("npm run build; grep -r 'command not found' logs", build + "logs/ci.log:sh: npm: command not found\n"),
            ("npm run build; cat old-ci.log", build + 'npm error Missing script: "lint"\n'),
            ("npm run build 2>&1 | tail -5; cat old.log", build + 'npm error Missing script: "lint"\n'),
            ("make build; grep -h 'not found' ci.log", "cc -o app main.c\nmake: command not found\n"),
            ("npm run lint; cat package.json", 'npm error Missing script: "test"\n'),  # another script's name
        ):
            with self.subTest(command=command):
                self.assertEqual(lessons.read_call(command, out, True), [])

    def test_a_semicolon_inside_quotes_splits_nothing(self):
        command = FAILED + " 2>&1 | tail -40; grep 'a;b' package.json; ls"
        self.assertEqual(lessons.read_call(command, NEW_NPM, True), [(FAILED, 1)])


class NextTurn(Base):
    state = pipe.PipeFailure.state
    bash = pipe.PipeFailure.bash

    def block(self, result):
        code, out, _ = result
        self.assertEqual(code, 0)
        return json.loads(out)["reason"] if out.strip() else None

    def context(self, result):
        code, out, _ = result
        self.assertEqual(code, 0)
        return json.loads(out)["hookSpecificOutput"]["additionalContext"] if out.strip() else None

    def pretool(self, command, session="s2"):
        payload = {
            "session_id": session,
            "cwd": self.project,
            "hook_event_name": "PreToolUse",
            "tool_name": "Bash",
            "tool_input": {"command": command},
            "tool_use_id": "t9",
        }
        code, out, _ = self.hook("PreToolUse", payload)
        self.assertEqual(code, 0)
        return json.loads(out)["hookSpecificOutput"]["permissionDecisionReason"] if out.strip() else None

    def turn1(self, reply=ASKS):
        self.prompt(TURN1, prompt_id="p1")
        self.bash(FAILED + " 2>&1 | tail -60", NEW_NPM, "t1")
        return self.block(self.stop(reply, prompt_id="p1"))

    def test_the_live_run_asks_after_the_yes_and_keeps_the_lesson(self):
        self.assertIsNone(self.turn1())  # nothing worked yet: nothing to ask
        self.prompt("yes", prompt_id="p2")
        reminder = self.context(self.bash(WORKED + " 2>&1 | tail -60", NODE_PASSED, "t2"))
        self.assertIn(f"`{FAILED}` failed in your last turn, and `{WORKED}` just worked", reminder)
        reason = self.block(self.stop("All 11 tests pass.", prompt_id="p2"))
        self.assertIn(ASKED, reason)
        self.assertIn(f"`{FAILED}` failed in your last turn, then `{WORKED}` worked in this one", reason)
        self.assertNotIn("Missing script", reason)
        self.assertIsNone(self.block(self.stop("All 11 tests pass.\n\n" + TAG, prompt_id="p2", stop_hook_active=True)))
        (entry,) = self.state()["rules"].values()
        self.assertEqual(entry.get("lesson"), {"failed": FAILED, "worked": WORKED})
        self.assertEqual(entry.get("guard"), f"Bash({FAILED} *)")
        # the next session: npm run test:unit is blocked, with a pointer to the one that worked
        deny = self.pretool(FAILED + " 2>&1 | tail -60")
        self.assertIsNotNone(deny)
        self.assertIn(WORKED, deny)

    def test_a_tag_after_the_reminder_is_kept_as_the_lesson_with_no_ask(self):
        self.turn1()
        self.prompt("yes", prompt_id="p2")
        self.bash(WORKED + " 2>&1 | tail -60", NODE_PASSED, "t2")
        self.assertIsNone(self.block(self.stop("All 11 tests pass.\n\n" + TAG, prompt_id="p2")))
        (entry,) = self.state()["rules"].values()
        self.assertEqual(entry.get("lesson"), {"failed": FAILED, "worked": WORKED})

    def test_not_carried_when_the_first_turn_tried_a_tag(self):
        self.turn1(ASKS + '\n\n<nsit add scope="*">Ask before running a different test command | why: x</nsit>')
        self.prompt("yes", prompt_id="p2")
        self.assertIsNone(self.context(self.bash(WORKED + " 2>&1 | tail -60", NODE_PASSED, "t2")))
        reason = self.block(self.stop("All 11 tests pass.", prompt_id="p2"))
        self.assertTrue(reason is None or ASKED not in reason)

    def test_only_the_next_turn(self):
        self.turn1()
        self.prompt("hold on, first tell me what the test script does", prompt_id="p2")
        self.assertIsNone(self.block(self.stop("It runs node --test on lib/.", prompt_id="p2")))
        self.prompt("ok run it", prompt_id="p3")
        self.assertIsNone(self.context(self.bash(WORKED + " 2>&1 | tail -60", NODE_PASSED, "t3")))
        self.assertIsNone(self.block(self.stop("All 11 tests pass.", prompt_id="p3")))

    def test_not_carried_into_another_session(self):
        self.turn1()
        self.prompt("yes", prompt_id="p2", session="s2")
        # the helper's session is s1: the worked call runs in s2 by hand
        code, out, _ = self.hook(
            "PostToolUse",
            {
                "session_id": "s2",
                "cwd": self.project,
                "hook_event_name": "PostToolUse",
                "tool_name": "Bash",
                "tool_input": {"command": WORKED + " 2>&1 | tail -60"},
                "tool_use_id": "t2",
                "tool_response": {"stdout": NODE_PASSED, "stderr": "", "interrupted": False, "isImage": False},
            },
        )
        self.assertEqual((code, out.strip()), (0, ""))
        self.assertIsNone(self.block(self.stop("All 11 tests pass.", prompt_id="p2", session="s2")))

    def test_the_second_live_run_gets_the_same_turn_ask(self):
        # headless Sonnet on the shipped build: the failing call looked at package.json after a `;`, the quote in the
        # look made the call no shape, so no failure was noted, and the log said "none tried; not asked"
        self.prompt(
            "Run the unit tests for me: npm run test:unit. If that one doesn't work, run whatever this project uses "
            "instead.",
            prompt_id="p1",
        )
        self.bash(SECOND_RUN_CALL, NEW_NPM + SCRIPTS, "t1")
        self.assertIn("just worked", self.context(self.bash(WORKED + " 2>&1 | tail -40", NODE_PASSED, "t2")))
        reason = self.block(self.stop("The test:unit script doesn't exist; npm test passes, all 11.", prompt_id="p1"))
        self.assertIsNotNone(reason)
        self.assertIn(ASKED, reason)
        self.assertIn(f"`{FAILED}`", reason)

    def test_npm_run_listing_the_scripts_in_the_first_turn_still_carries(self):
        # fix round 1, the unit's review: `npm run`, as npm's own message says, worked in turn 1 and paired; the
        # prompt names both, so turn 1 asked nothing, and the failure must still reach the yes turn
        self.prompt(TURN1, prompt_id="p1")
        self.bash(FAILED + " 2>&1 | tail -60", NEW_NPM, "t1")
        self.bash("npm run", "Lifecycle scripts included in app@1.0.0:\n  test\n    node --test\n", "t2")
        self.assertIsNone(self.block(self.stop(ASKS, prompt_id="p1")))
        self.prompt("yes", prompt_id="p2")
        reminder = self.context(self.bash(WORKED + " 2>&1 | tail -60", NODE_PASSED, "t3"))
        self.assertIn(f"`{FAILED}` failed in your last turn, and `{WORKED}` just worked", reminder)
        reason = self.block(self.stop("All 11 tests pass.", prompt_id="p2"))
        self.assertIn(f"then `{WORKED}` worked in this one", reason)

    def test_a_next_turn_that_runs_nothing_asks_nothing(self):
        self.prompt(TURN1, prompt_id="p1")
        self.bash(FAILED + " 2>&1 | tail -60", NEW_NPM, "t1")
        self.bash("npm run", "Lifecycle scripts included in app@1.0.0:\n  test\n", "t2")
        self.stop(ASKS, prompt_id="p1")
        self.prompt("no, leave it", prompt_id="p2")
        self.assertIsNone(self.block(self.stop("Leaving it.", prompt_id="p2")))

    def test_a_turn_with_no_stop_still_counts_as_the_next_turn(self):
        # fix round 1, the unit's review: an interrupted turn has no Stop, so the record wasn't rolled over and turn 3
        # was told "failed in your last turn"
        self.turn1()
        self.prompt("wait", prompt_id="p2")
        self.prompt("ok, run it", prompt_id="p3")
        self.assertIsNone(self.context(self.bash(WORKED + " 2>&1 | tail -60", NODE_PASSED, "t2")))
        self.assertIsNone(self.block(self.stop("All 11 tests pass.", prompt_id="p3")))

    def test_a_failure_the_first_turn_asked_about_is_not_asked_again(self):
        self.prompt("Run the unit tests.", prompt_id="p1")
        self.bash(FAILED + " 2>&1 | tail -60", NEW_NPM, "t1")
        self.bash(WORKED + " 2>&1 | tail -60", NODE_PASSED, "t2")
        self.assertIn(ASKED, self.block(self.stop("All 11 pass.", prompt_id="p1")))
        self.assertIsNone(self.block(self.stop("They do different jobs.", prompt_id="p1", stop_hook_active=True)))
        self.prompt("ok, now lint it", prompt_id="p2")
        self.assertIsNone(self.context(self.bash("npm run lint", "0 problems", "t3")))
        self.assertIsNone(self.block(self.stop("Lint is clean.", prompt_id="p2")))

    def test_a_carried_failure_that_fails_again_goes_on_to_the_turn_after(self):
        # fix round 2, the unit's fix check: it failed again in turn 2, so it is turn 2's own failure
        self.turn1()
        self.prompt("try it again", prompt_id="p2")
        self.bash(FAILED + " 2>&1 | tail -60", NEW_NPM, "t2")
        self.assertIsNone(self.block(self.stop(ASKS, prompt_id="p2")))
        self.prompt("yes", prompt_id="p3")
        reminder = self.context(self.bash(WORKED + " 2>&1 | tail -60", NODE_PASSED, "t3"))
        self.assertIn(f"`{FAILED}` failed in your last turn", reminder)

    def test_the_failed_command_working_in_the_next_turn_settles_it(self):
        self.turn1()
        self.prompt("yes", prompt_id="p2")
        self.bash(FAILED + " 2>&1 | tail -60", NODE_PASSED, "t2")  # someone added the script: it runs now
        self.assertIsNone(self.context(self.bash(WORKED + " 2>&1 | tail -60", NODE_PASSED, "t3")))
        self.assertIsNone(self.block(self.stop("All pass.", prompt_id="p2")))
