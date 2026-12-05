import os
import subprocess
import sys
import tempfile
import unittest

HOOKS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".claude", "hooks")
sys.path.insert(0, HOOKS)

import fingerprint  # noqa: E402
import reviewer_bash_guard  # noqa: E402
import untested_stop  # noqa: E402
import worklog_guard  # noqa: E402

CLAUDE_MD = "# Repo\n\nRules here.\n\n<work-log>\nKeep a log.\n</work-log>\n"


CLEAN_ENV = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}


def sh(root, *args):
    subprocess.run(args, cwd=root, check=True, capture_output=True, env=CLEAN_ENV)


class Repo:
    def __enter__(self):
        self.tmp = tempfile.TemporaryDirectory()
        r = self.root = self.tmp.name
        sh(r, "git", "init", "-q")
        sh(r, "git", "symbolic-ref", "HEAD", "refs/heads/main")  # git < 2.28 has no init -b
        sh(r, "git", "config", "user.email", "t@example.invalid")
        sh(r, "git", "config", "user.name", "t")
        os.makedirs(os.path.join(r, ".worklog"))
        self.write("CLAUDE.md", CLAUDE_MD)
        self.write(".worklog/2026-01-01T000000Z-old.md", "old entry\n")
        self.write("a.txt", "a\n")
        sh(r, "git", "add", "-A")
        sh(r, "git", "commit", "-q", "-m", "init")
        return self

    def write(self, rel, text):
        with open(os.path.join(self.root, rel), "w") as f:
            f.write(text)

    def __exit__(self, *a):
        self.tmp.cleanup()


class WorklogGuard(unittest.TestCase):
    def decide(self, repo, tool, **ti):
        return worklog_guard.decide({"tool_name": tool, "tool_input": ti, "cwd": repo.root}, repo.root)

    def test_edit_outside_block_allowed(self):
        with Repo() as r:
            self.assertIsNone(self.decide(r, "Edit", file_path="CLAUDE.md",
                                          old_string="Rules here.", new_string="Rules here.\n- smallest diff"))

    def test_edit_inside_block_denied(self):
        with Repo() as r:
            self.assertIsNotNone(self.decide(r, "Edit", file_path="CLAUDE.md",
                                             old_string="Keep a log.", new_string="Keep no log."))

    def test_write_dropping_block_denied(self):
        with Repo() as r:
            self.assertIsNotNone(self.decide(r, "Write", file_path="CLAUDE.md", content="# Repo\n"))

    def test_write_keeping_block_allowed(self):
        with Repo() as r:
            self.assertIsNone(self.decide(r, "Write", file_path="CLAUDE.md",
                                          content=CLAUDE_MD.replace("Rules here.", "New rules.")))

    def test_existing_entry_denied_new_entry_allowed(self):
        with Repo() as r:
            self.assertIsNotNone(self.decide(r, "Edit", file_path=".worklog/2026-01-01T000000Z-old.md",
                                             old_string="old", new_string="new"))
            self.assertIsNone(self.decide(r, "Write", file_path=".worklog/2026-02-01T000000Z-new.md",
                                          content="x"))

    def test_case_variants_denied(self):
        with Repo() as r:
            if not os.path.exists(os.path.join(r.root, "claude.md")):
                self.skipTest("case-sensitive file system")
            self.assertIsNotNone(self.decide(r, "Edit", file_path="claude.md",
                                             old_string="Keep a log.", new_string="x"))
            self.assertIsNotNone(self.decide(r, "Edit", file_path=".WORKLOG/2026-01-01T000000Z-old.md",
                                             old_string="old", new_string="new"))

    def test_unmatched_edit_denied(self):
        with Repo() as r:
            self.assertIsNotNone(self.decide(r, "Edit", file_path="CLAUDE.md",
                                             old_string="Keep a \u201clog\u201d.", new_string="x"))

    def test_other_files_allowed(self):
        with Repo() as r:
            self.assertIsNone(self.decide(r, "Write", file_path="a.txt", content="b"))


class Fingerprint(unittest.TestCase):
    def test_stable_across_commit_and_ignores_worklog(self):
        with Repo() as r:
            r.write("a.txt", "changed\n")
            before = fingerprint.fingerprint(r.root)
            r.write(".worklog/2026-03-01T000000Z-new.md", "log\n")
            self.assertEqual(before, fingerprint.fingerprint(r.root))
            sh(r.root, "git", "add", "-A")
            sh(r.root, "git", "commit", "-q", "-m", "c")
            self.assertEqual(before, fingerprint.fingerprint(r.root))

    def test_changes_with_content_and_untracked_files(self):
        with Repo() as r:
            fp = fingerprint.fingerprint(r.root)
            r.write("new.txt", "n\n")
            self.assertNotEqual(fp, fingerprint.fingerprint(r.root))


class UntestedStop(unittest.TestCase):
    def record(self, r):
        with open(fingerprint.stamp_path(r.root), "w") as f:
            f.write(fingerprint.fingerprint(r.root))

    def test_clean_tree_never_blocks(self):
        with Repo() as r:
            self.assertIsNone(untested_stop.decide({}, r.root))

    def test_edit_after_test_blocks_once(self):
        with Repo() as r:
            self.record(r)
            r.write("a.txt", "edited\n")
            self.assertIsNotNone(untested_stop.decide({}, r.root))
            self.assertIsNone(untested_stop.decide({"stop_hook_active": True}, r.root))

    def test_tested_changes_and_new_log_entry_pass(self):
        with Repo() as r:
            r.write("a.txt", "edited\n")
            self.record(r)
            r.write(".worklog/2026-03-01T000000Z-new.md", "log\n")
            self.assertIsNone(untested_stop.decide({}, r.root))


class ReviewerBashGuard(unittest.TestCase):
    def test_allowed(self):
        for c in ["./test", "./check", "git diff HEAD~1", "git log --oneline -5", "cat README.md",
                  "claude plugin validate solution", "grep -rn foo solution", "python3 -m unittest discover -s tests -q"]:
            self.assertIsNone(reviewer_bash_guard.decide(c), c)

    def test_denied(self):
        for c in ["touch x", "rm -rf solution", "git commit -m x", "git checkout -- a", "cat a > b",
                  "ls; rm x", "ls && touch x", "cat a | tee b", "echo $(rm x)", "sed -i s/a/b/ f",
                  "python3 -c 'open(\"x\",\"w\")'", "find . -delete", "find . -exec rm {} +",
                  "git diff --output=x", 'git diff --out""put=x', 'find f -name v "-delete"',
                  "find . -maxdepth 0 -fls CLAUDE.md", 'bash -n +n -c "touch x"',
                  "python3 -m unittest evil", 'git log --ext""-diff', "git diff --textconv",
                  "git -C /repo diff --output=x", "git -C /repo commit -m x"]:
            self.assertIsNotNone(reviewer_bash_guard.decide(c), c)


if __name__ == "__main__":
    unittest.main()
