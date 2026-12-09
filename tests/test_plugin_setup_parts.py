"""Setup parts before the command: `cd <dir>` and `export NAME=value`, joined by `&&` or `;`, are skipped and the
command after them is read (the person's call, 9 Dec: "a failed command that starts with cd and export PATH gets no
lesson and no ask. like cd app && export PATH=/x/bin:$PATH; npm run test:unit 2>&1 | tail -15. the reader should skip
those parts and read the real command").

A failure after them counts only when the output shows it is the command's own and holds no line from a cd or an
export that failed: after a failed `cd x;` the command runs in another folder."""

import json

import plugin_support  # noqa: F401  (import path)
import test_plugin_pipe_failure as pipe
from nsit import lessons
from test_plugin_hooks import Base

FAILED, WORKED, NEW_NPM, NODE_PASSED, NODE_FAILED = (
    pipe.FAILED,
    pipe.WORKED,
    pipe.NEW_NPM,
    pipe.NODE_PASSED,
    pipe.NODE_FAILED,
)
SETUP = "cd app && export PATH=/x/bin:$PATH; "
# the call as the person found it
LIVE = SETUP + FAILED + " 2>&1 | tail -15"
SCRIPTS = '  "scripts": {\n    "test": "tsx --test lib/*.test.ts"\n  },\n'


class Reader(Base):
    def test_the_live_call_reads_as_the_command_failing(self):
        self.assertEqual(lessons.read_call(LIVE, NEW_NPM, True), [(FAILED, 1)])

    def test_other_setup_forms(self):
        cases = [  # (command, output, the call exited 0, what was read)
            ("cd app; export PATH=/x/bin:$PATH; " + FAILED + " 2>&1 | tail -15", NEW_NPM, True, [(FAILED, 1)]),
            ("export PATH=${HOME}/bin:$PATH && " + FAILED + " | tail -5", pipe.OLD_NPM, True, [(FAILED, 1)]),
            ("export CI=1 NODE_ENV=test; " + WORKED + " 2>&1 | tail -30", NODE_PASSED, True, [(WORKED, 0)]),
            (SETUP + WORKED + " 2>&1 | tail -30", NODE_FAILED, True, [(WORKED, 1)]),
            (SETUP + WORKED + " 2>&1 | tail -30", NODE_PASSED, True, [(WORKED, 0)]),
            (SETUP + WORKED, "", True, [(WORKED, 0)]),
            (SETUP + FAILED + " 2>&1 | head -20", NEW_NPM, True, [(FAILED, 1)]),
            (SETUP + FAILED + ' 2>&1 | tail -15; echo "exit=${PIPESTATUS[0]}"', NEW_NPM + "exit=1", True, [(FAILED, 1)]),
            # then a look after it, as in the second live run
            (LIVE + "; grep -A5 '\"scripts\"' package.json", NEW_NPM + SCRIPTS, True, [(FAILED, 1)]),
            # a cd alone before `&&`, read the same way
            ("cd app && " + FAILED + " 2>&1 | tail -15", NEW_NPM, True, [(FAILED, 1)]),
        ]  # fmt: skip
        for command, output, ok, expected in cases:
            with self.subTest(command=command):
                self.assertEqual(lessons.read_call(command, output, ok), expected)

    def test_what_still_reads_as_nothing(self):
        bash_cd = "bash: line 1: cd: app: No such file or directory\n"
        zsh_cd = "cd: no such file or directory: app\n"
        bad_export = "bash: export: `1x=y': not a valid identifier\n"
        for command, output, ok in (
            # a cd that failed: the command ran in another folder
            (LIVE, bash_cd + NEW_NPM, True),
            (LIVE, zsh_cd + NEW_NPM, True),
            ("cd app; " + FAILED + " 2>&1 | tail -15", zsh_cd + NEW_NPM, True),
            ("export 1x=y; " + FAILED + " 2>&1 | tail -15", bad_export + NEW_NPM, True),
            (LIVE + "; ls", bash_cd + NEW_NPM, True),
            # a plain failure: no output to tell the cd's code from the command's
            (SETUP + FAILED, "", False),
            ("cd wrongdir && make test", "", False),
            # the setup must be plain: no substitution, no quotes
            ("export PATH=$(npm bin):$PATH; " + FAILED + " 2>&1 | tail -15", NEW_NPM, True),
            ("export X='a b'; " + FAILED + " 2>&1 | tail -15", NEW_NPM, True),
            # a call between the setup and the command: mixed in, as before
            (SETUP + "make build; " + FAILED + " 2>&1 | tail -15", NEW_NPM, True),
            # nothing after the setup
            ("cd app && export PATH=/x/bin:$PATH", "", True),
        ):
            with self.subTest(command=command, output=output[:30]):
                self.assertNotIn((FAILED, 1), lessons.read_call(command, output, ok))
                self.assertNotIn(("make test", 1), lessons.read_call(command, output, ok))


class Hooks(Base):
    state = pipe.PipeFailure.state
    bash = pipe.PipeFailure.bash

    def test_the_live_call_then_one_that_works_asks_once(self):
        self.prompt("Run the unit tests for me: npm run test:unit", prompt_id="p1")
        self.bash(LIVE, NEW_NPM, "t1")
        code, out, _ = self.bash(SETUP + WORKED + " 2>&1 | tail -15", NODE_PASSED, "t2")
        self.assertEqual(code, 0)
        self.assertIn(f"`{FAILED}`", json.loads(out)["hookSpecificOutput"]["additionalContext"])
        code, out, _ = self.stop("All 11 tests pass.", prompt_id="p1")
        self.assertEqual(code, 0)
        reason = json.loads(out)["reason"]
        self.assertIn("kept no lesson", reason)
        self.assertIn(f"`{FAILED}`", reason)
        self.assertIn(f"`{WORKED}`", reason)
