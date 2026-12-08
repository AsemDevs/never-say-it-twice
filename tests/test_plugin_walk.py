"""The project walk (expiry.Files): its time budget is its only limit, and a walk that runs out of time is logged
as checks skipped (the person, 8 Dec: a project with 24,000 files, most in `.next` and `vendor`, had a stale
CLAUDE.md line go unflagged because of a 20,000 file cap, while the walk itself took about 0.02 s)."""

import io
import json
import os
import shutil
import tempfile
import unittest
from unittest import mock

import plugin_support  # noqa: F401  (import path)
from nsit import expiry, handwritten, main

MANY = 20_050  # past the old 20,000 file cap


class Walk(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="nsit-walk-")
        self.addCleanup(shutil.rmtree, self.root)

    def write(self, rel, text="\n"):
        path = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def build_folders(self):
        """The person's shape: most files in a build folder and a vendor folder, and folders the walk reaches after
        them (the old cap was checked as each folder was entered)."""
        for folder, count in ((".next/cache", MANY // 2), ("vendor/lib", MANY - MANY // 2 - 1), ("vendor/zz", 1)):
            os.makedirs(os.path.join(self.root, folder))
            for i in range(count):
                open(os.path.join(self.root, folder, f"f{i}.js"), "w").close()

    def test_a_walk_past_twenty_thousand_files_is_complete(self):
        self.build_folders()
        files = expiry.Files(self.root)
        self.assertEqual(len(files.files() or []), MANY)
        self.assertTrue(files.complete)
        self.assertFalse(files.out_of_time)

    def test_a_stale_line_is_flagged_in_a_project_past_twenty_thousand_files(self):
        self.build_folders()
        self.write("web/src/app.ts")
        self.write("CLAUDE.md", "# P\n\n- Settings live in `web/src/settings.ts`.\n")
        found = handwritten.stale_lines(self.root)
        self.assertEqual([(s["span"], s["now"]) for s in found], [("web/src/settings.ts", None)])

    def test_a_walk_out_of_time_says_so(self):
        self.write("src/app.ts")
        files = expiry.Files(self.root, deadline=0)
        self.assertIsNone(files.files())
        self.assertTrue(files.out_of_time)

    def test_a_walk_that_cannot_read_a_folder_is_not_out_of_time(self):
        files = expiry.Files(os.path.join(self.root, "missing"))
        self.assertIsNone(files.files())
        self.assertFalse(files.out_of_time)


class Hook(unittest.TestCase):
    """SessionStart in-process, with the walk's budget spent before it starts."""

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="nsit-walk-hook-")
        self.addCleanup(shutil.rmtree, self.root)
        with open(os.path.join(self.root, "CLAUDE.md"), "w", encoding="utf-8") as f:
            f.write("# P\n\n- Settings live in `src/settings.ts`.\n")

    def run_start(self, budget):
        logged = []
        payload = {"session_id": "s1", "source": "startup", "cwd": self.root, "hook_event_name": "SessionStart"}
        stdin = io.TextIOWrapper(io.BytesIO(json.dumps(payload).encode("utf-8")))
        patches = (
            mock.patch.object(expiry, "BUDGET", budget),
            mock.patch.object(main, "log", lambda event, message: logged.append((event, str(message)))),
            mock.patch.object(main.sys, "stdin", stdin),
            mock.patch.object(main.sys, "stdout", io.TextIOWrapper(io.BytesIO())),
            mock.patch.dict(os.environ, {"CLAUDE_PROJECT_DIR": self.root}),
        )
        for p in patches:
            p.start()
            self.addCleanup(p.stop)
        main.main(["nsit", "SessionStart"])
        return logged

    def test_a_session_start_whose_walk_runs_out_of_time_logs_the_checks_as_skipped(self):
        logged = self.run_start(budget=-1)
        skipped = [m for e, m in logged if e == "SessionStart" and "skipped" in m]
        self.assertEqual(len(skipped), 1, logged)
        self.assertIn("ran out of its time budget", skipped[0])

    def test_a_session_start_in_time_logs_nothing_skipped(self):
        logged = self.run_start(budget=expiry.BUDGET)
        self.assertEqual([m for _, m in logged if "skipped" in m], [], logged)

    def test_session_start_walks_the_project_once(self):
        made = []
        real = expiry.Files

        def counted(*args, **kw):
            made.append(args)
            return real(*args, **kw)

        with mock.patch.object(expiry, "Files", counted):
            self.run_start(budget=expiry.BUDGET)
        self.assertEqual(len(made), 1, made)


if __name__ == "__main__":
    unittest.main()
