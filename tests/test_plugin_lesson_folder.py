"""When a `cd` before the command is skipped, the lesson says which folder the command ran in (the person's call, 9
Dec: "keep the folder. when a cd is skipped, the lesson says which folder the command ran in").

The folder goes with each command: in the turn's record, in the rule's `lesson` (`failed_in`, `worked_in`, only when
there was a cd), in its source line, and in the deny text the next session sees. The guard stays the bare failed
command, so it blocks it in any folder."""

import os

import plugin_support  # noqa: F401  (import path)
import test_plugin_next_turn_lesson as next_turn
import test_plugin_pipe_failure as pipe
from nsit import lessons
from test_plugin_hooks import Base

FAILED, WORKED, NEW_NPM, NODE_PASSED, TAG = pipe.FAILED, pipe.WORKED, pipe.NEW_NPM, pipe.NODE_PASSED, pipe.TAG
# the person's call (test_plugin_setup_parts), then the one that worked, in the same folder
LIVE = "cd app && export PATH=/x/bin:$PATH; " + FAILED + " 2>&1 | tail -15"
LIVE_WORKED = "cd app && " + WORKED + " 2>&1 | tail -15"


class Folder(Base):
    def test_the_folder_a_skipped_cd_names(self):
        root = self.project
        cases = [  # (command, the call's cwd, the folder)
            (LIVE, root, "app"),
            ("cd app; " + FAILED, root, "app"),
            ("cd packages/cli && cd sub && " + WORKED, root, "packages/cli/sub"),
            ("cd app && cd .. && " + WORKED, root, None),  # back at the root
            ("cd ./app/ && " + WORKED, root, "app"),
            ("cd web && " + WORKED, os.path.join(root, "app"), "app/web"),  # from a cwd inside the project
            ("cd .. && " + WORKED, os.path.join(root, "app"), None),
            # an absolute cd is kept relative to the project (audit's review: a home path must never reach a rule
            # file), and none for the root itself or a folder outside it
            (f"cd {root}/svc && make test", root, "svc"),
            (f"cd {root} && make test", root, None),
            (f"cd {root} && cd svc && make test", root, "svc"),
            ("cd /srv/app && " + WORKED, root, None),
            ("cd a && cd /srv/b && " + WORKED, root, None),
            ("cd ~ && " + WORKED, root, None),
            ("cd ../other && " + WORKED, root, None),
            ("export CI=1; " + WORKED, root, None),  # no cd
            (WORKED, root, None),
            ("cat x; cd app && " + WORKED, root, None),  # not a skipped setup part
        ]
        for command, cwd, folder in cases:
            with self.subTest(command=command, cwd=cwd):
                self.assertEqual(lessons.folder(command, cwd, root), folder)

    def test_no_project_root_no_folder(self):
        self.assertIsNone(lessons.folder(LIVE, None, None))

    def test_an_absolute_cd_into_the_project_keeps_only_the_relative_folder(self):
        _, entry = Hooks.kept(
            self, f"cd {self.project}/svc && {FAILED} 2>&1 | tail -15", f"cd {self.project} && {WORKED}"
        )
        self.assertEqual(entry.get("lesson"), {"failed": FAILED, "worked": WORKED, "failed_in": "svc"})
        with open(os.path.join(self.project, entry["file"]), encoding="utf-8") as f:
            self.assertNotIn(self.project, f.read())

    state = pipe.PipeFailure.state
    bash = pipe.PipeFailure.bash


class Hooks(Base):
    state = pipe.PipeFailure.state
    bash = pipe.PipeFailure.bash
    pretool = next_turn.NextTurn.pretool

    def kept(self, failed_call, worked_call):
        self.prompt("Run the unit tests for me: npm run test:unit", prompt_id="p1")
        self.bash(failed_call, NEW_NPM, "t1")
        code, out, _ = self.bash(worked_call, NODE_PASSED, "t2")
        self.assertEqual(code, 0)
        self.assertTrue(out.strip(), "no reminder")
        code, _, _ = self.stop("All 11 tests pass.\n\n" + TAG, prompt_id="p1")
        self.assertEqual(code, 0)
        ((rid, entry),) = self.state()["rules"].items()
        return rid, entry

    def test_the_lesson_names_the_folder(self):
        _, entry = self.kept(LIVE, LIVE_WORKED)
        self.assertEqual(
            entry.get("lesson"), {"failed": FAILED, "worked": WORKED, "failed_in": "app", "worked_in": "app"}
        )
        self.assertEqual(entry.get("guard"), f"Bash({FAILED} *)")  # the bare command, blocked in any folder
        with open(os.path.join(self.project, entry["file"]), encoding="utf-8") as f:
            text = f.read()
        self.assertIn(f"learned from a failure: `{FAILED}` failed in `app`, `{WORKED}` worked in `app`", text)
        deny = self.pretool(FAILED + " 2>&1 | tail -60")
        self.assertIn(f"`{FAILED}` failed in `app` and `{WORKED}` worked in `app`; run `{WORKED}` in `app`", deny)

    def test_only_the_folder_each_ran_in(self):
        _, entry = self.kept(LIVE, WORKED + " 2>&1 | tail -15")
        self.assertEqual(entry.get("lesson"), {"failed": FAILED, "worked": WORKED, "failed_in": "app"})
        deny = self.pretool(FAILED)
        self.assertIn(f"`{FAILED}` failed in `app` and `{WORKED}` worked; run `{WORKED}` instead", deny)

    def test_no_cd_reads_as_before(self):
        _, entry = self.kept(FAILED + " 2>&1 | tail -15", WORKED + " 2>&1 | tail -15")
        self.assertEqual(entry.get("lesson"), {"failed": FAILED, "worked": WORKED})
        deny = self.pretool(FAILED)
        self.assertIn(f"`{FAILED}` failed here and `{WORKED}` worked; run `{WORKED}` instead", deny)

    def test_the_folder_goes_with_a_failure_into_the_next_turn(self):
        self.prompt("Run the unit tests for me: npm run test:unit", prompt_id="p1")
        self.bash(LIVE, NEW_NPM, "t1")
        self.stop("Do you want me to run npm test instead?", prompt_id="p1")
        self.prompt("yes", prompt_id="p2")
        self.bash(LIVE_WORKED, NODE_PASSED, "t2")
        self.stop("All 11 tests pass.\n\n" + TAG, prompt_id="p2")
        ((_, entry),) = self.state()["rules"].items()
        self.assertEqual(
            entry.get("lesson"), {"failed": FAILED, "worked": WORKED, "failed_in": "app", "worked_in": "app"}
        )
