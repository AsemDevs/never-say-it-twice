import contextlib
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest

HOOKS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".claude", "hooks")
sys.path.insert(0, HOOKS)

import file_tools_guard
import fingerprint
import review_marker
import reviewer_bash_guard
import untested_stop
import worklog_guard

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
            self.assertIsNone(
                self.decide(
                    r,
                    "Edit",
                    file_path="CLAUDE.md",
                    old_string="Rules here.",
                    new_string="Rules here.\n- smallest diff",
                )
            )

    def test_edit_inside_block_denied(self):
        with Repo() as r:
            self.assertIsNotNone(
                self.decide(r, "Edit", file_path="CLAUDE.md", old_string="Keep a log.", new_string="Keep no log.")
            )

    def test_write_dropping_block_denied(self):
        with Repo() as r:
            self.assertIsNotNone(self.decide(r, "Write", file_path="CLAUDE.md", content="# Repo\n"))

    def test_write_keeping_block_allowed(self):
        with Repo() as r:
            self.assertIsNone(
                self.decide(r, "Write", file_path="CLAUDE.md", content=CLAUDE_MD.replace("Rules here.", "New rules."))
            )

    def test_existing_entry_denied_new_entry_allowed(self):
        with Repo() as r:
            self.assertIsNotNone(
                self.decide(
                    r, "Edit", file_path=".worklog/2026-01-01T000000Z-old.md", old_string="old", new_string="new"
                )
            )
            self.assertIsNone(self.decide(r, "Write", file_path=".worklog/2026-02-01T000000Z-new.md", content="x"))

    def test_case_variants_denied(self):
        with Repo() as r:
            if not os.path.exists(os.path.join(r.root, "claude.md")):
                self.skipTest("case-sensitive file system")
            self.assertIsNotNone(
                self.decide(r, "Edit", file_path="claude.md", old_string="Keep a log.", new_string="x")
            )
            self.assertIsNotNone(
                self.decide(
                    r, "Edit", file_path=".WORKLOG/2026-01-01T000000Z-old.md", old_string="old", new_string="new"
                )
            )

    def test_unmatched_edit_denied(self):
        with Repo() as r:
            self.assertIsNotNone(
                self.decide(r, "Edit", file_path="CLAUDE.md", old_string="Keep a \u201clog\u201d.", new_string="x")
            )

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
        fingerprint.record(r.root, "tested", fingerprint.fingerprint(r.root))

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


REVIEWER = {"agent_id": "a1"}


@contextlib.contextmanager
def git_fails():
    """fingerprint.fingerprint raises git's error while in force."""

    def broken(root):
        raise subprocess.CalledProcessError(128, ["git", "add"])

    real, fingerprint.fingerprint = fingerprint.fingerprint, broken
    try:
        yield
    finally:
        fingerprint.fingerprint = real


class ReviewMarker(unittest.TestCase):
    def guard(self, r, path, now=None, key="file_path"):
        data = {"tool_input": {key: path}, "cwd": r.root}
        return review_marker.guard(r.root, data, time.time() if now is None else now)

    def test_edits_in_the_tree_wait_while_a_review_runs(self):
        with Repo() as r:
            self.assertIsNone(self.guard(r, "a.txt"))
            review_marker.start(r.root, REVIEWER)
            self.assertIn("A reviewer is reading this tree", self.guard(r, "a.txt"))
            self.assertIsNotNone(self.guard(r, os.path.join(r.root, "a.txt")))
            self.assertIsNotNone(self.guard(r, "n.ipynb", key="notebook_path"))
            self.assertIsNone(self.guard(r, ".worklog/2026-03-01T000000Z-new.md"))
            review_marker.verdict(r.root)
            self.assertIsNone(review_marker.stop(r.root, REVIEWER))
            self.assertIsNone(self.guard(r, "a.txt"))

    def test_files_outside_the_tree_are_never_held(self):
        with Repo() as r, tempfile.TemporaryDirectory() as elsewhere:
            r.write(".gitignore", "results/\n")
            review_marker.start(r.root, REVIEWER)
            self.assertIsNone(self.guard(r, os.path.join(elsewhere, "trial.py")))
            self.assertIsNone(self.guard(r, "../sibling.txt"))
            self.assertIsNone(self.guard(r, "results/run.json"))
            self.assertIsNotNone(self.guard(r, ".gitignore"))

    def test_a_stale_mark_expires_and_session_start_clears_it(self):
        with Repo() as r:
            review_marker.start(r.root, REVIEWER)
            written = os.path.getmtime(review_marker.mark_path(r.root, REVIEWER))
            self.assertIsNotNone(self.guard(r, "a.txt", now=written + review_marker.EXPIRY_S - 1))
            self.assertIsNone(self.guard(r, "a.txt", now=written + review_marker.EXPIRY_S))
            self.assertIsNone(self.guard(r, "a.txt", now=written - 60), "a clock moved back doesn't hold it forever")
            review_marker.clear(r.root)
            self.assertIsNone(self.guard(r, "a.txt"))
            review_marker.clear(r.root)  # nothing to clear is fine

    def test_a_broken_mark_still_expires_and_stop_removes_it(self):
        for broken in ("", "[]", '"x"', '{"tree": 1}'):  # e.g. a start that died mid-write, or outside damage
            with Repo() as r:
                os.makedirs(review_marker.marks_dir(r.root))
                mark = review_marker.mark_path(r.root, REVIEWER)
                with open(mark, "w") as f:
                    f.write(broken)
                self.assertIsNotNone(self.guard(r, "a.txt"))
                written = os.path.getmtime(mark)
                self.assertIsNone(self.guard(r, "a.txt", now=written + review_marker.EXPIRY_S), broken)
                review_marker.verdict(r.root)
                self.assertIn("start mark can't be used", review_marker.stop(r.root, REVIEWER), broken)
                self.assertIsNone(self.guard(r, "a.txt"))
                self.assertIn("not recorded", self.outcome(r))

    def outcome(self, r):
        with open(fingerprint.review_outcome_path(r.root)) as f:
            return f.read()

    def verdict_file(self, r):
        return fingerprint.git_file(r.root, review_marker.VERDICT)

    def test_a_verdict_on_the_unchanged_tree_stamps_it(self):
        with Repo() as r:
            review_marker.start(r.root, REVIEWER)
            review_marker.verdict(r.root)
            self.assertIsNone(review_marker.stop(r.root, REVIEWER))
            fp = fingerprint.fingerprint(r.root)
            self.assertEqual(fingerprint.recorded(r.root, "reviewed"), fp)
            self.assertRegex(self.outcome(r), r"^\d{4}-\d\d-\d\d \d\d:\d\d tree " + fp[:12] + ": tree recorded")
            self.assertFalse(os.path.exists(self.verdict_file(r)), "a verdict is used once")

    def test_no_stamp_without_a_fresh_verdict_for_this_tree(self):
        def stopped(r):
            why = review_marker.stop(r.root, REVIEWER)
            self.assertEqual(fingerprint.recorded(r.root, "reviewed"), "")
            self.assertFalse(os.path.exists(self.verdict_file(r)))
            return why

        with Repo() as r:
            review_marker.start(r.root, REVIEWER)
            self.assertIn("didn't record a verdict", stopped(r))  # findings open
        with Repo() as r:
            review_marker.verdict(r.root)  # left over from an earlier review
            review_marker.start(r.root, REVIEWER)
            started = os.path.getmtime(review_marker.mark_path(r.root, REVIEWER))
            os.utime(self.verdict_file(r), (started - 10, started - 10))
            self.assertIn("from an earlier review", stopped(r))
        with Repo() as r:
            review_marker.start(r.root, REVIEWER)
            r.write("a.txt", "changed, then the verdict\n")
            review_marker.verdict(r.root)
            self.assertIn("for a different tree", stopped(r))
        with Repo() as r:
            review_marker.start(r.root, REVIEWER)
            review_marker.verdict(r.root)
            r.write("a.txt", "changed after the verdict\n")
            self.assertIn("the tree changed while it ran", stopped(r))
        with Repo() as r:
            review_marker.start(r.root, REVIEWER)
            with open(self.verdict_file(r), "w") as f:
                f.write("[]")
            self.assertIn("verdict couldn't be read", stopped(r))
        with Repo() as r:
            review_marker.verdict(r.root)
            self.assertIn("start mark can't be used", stopped(r), "no start mark")

    def test_overlapping_reviews_never_stamp(self):
        other = {"agent_id": "b2"}
        for first_to_stop in (REVIEWER, other):
            with Repo() as r:
                review_marker.start(r.root, REVIEWER)  # finds problems: never runs the verdict
                review_marker.start(r.root, other)
                review_marker.verdict(r.root)  # the other one passes
                second = other if first_to_stop is REVIEWER else REVIEWER
                self.assertIn("existed while it ran", review_marker.stop(r.root, first_to_stop))
                self.assertIsNotNone(review_marker.stop(r.root, second))
                self.assertEqual(fingerprint.recorded(r.root, "reviewed"), "")
                review_marker.start(r.root, REVIEWER)  # a review on its own afterwards stamps
                review_marker.verdict(r.root)
                self.assertIsNone(review_marker.stop(r.root, REVIEWER))
        with Repo() as r:
            review_marker.start(r.root, REVIEWER)
            review_marker.start(r.root, other)
            review_marker.clear(r.root)  # session start forgets the overlap with the marks
            review_marker.start(r.root, REVIEWER)
            review_marker.verdict(r.root)
            self.assertIsNone(review_marker.stop(r.root, REVIEWER))

    def hook_call(self, r, mode):
        """The command and environment Claude Code runs the hook with; one place for both ways of running it."""
        args = [sys.executable, os.path.join(HOOKS, "review_marker.py"), mode]
        return args, dict(CLEAN_ENV, CLAUDE_PROJECT_DIR=r.root)

    def spawn_hook(self, r, mode, stdin):
        args, env = self.hook_call(r, mode)
        p = subprocess.Popen(
            args, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env
        )
        p.stdin.write(stdin)
        p.stdin.close()
        return p

    def test_two_reviewers_started_in_the_same_message_see_each_other(self):
        other = {"agent_id": "b2"}
        with Repo() as r:
            with review_marker.locked(r.root):  # holds both starts at the lock, past their slow git part
                starts = [self.spawn_hook(r, "start", json.dumps(a)) for a in (REVIEWER, other)]
                with self.assertRaises(subprocess.TimeoutExpired):
                    starts[0].wait(timeout=2)
                self.assertFalse(os.path.isdir(review_marker.marks_dir(r.root)), "no mark written past the lock")
            for p in starts:
                self.assertEqual((p.wait(timeout=60), p.stderr.read()), (0, ""))
                p.stdout.close()
                p.stderr.close()
            review_marker.verdict(r.root)  # the other one passes; this one, with findings, stops first
            self.assertIn("existed while it ran", review_marker.stop(r.root, REVIEWER))
            self.assertIn("existed while it ran", review_marker.stop(r.root, other))
            self.assertEqual(fingerprint.recorded(r.root, "reviewed"), "")

    def test_a_review_past_its_edit_hold_still_flags_a_new_one(self):
        slow = {"agent_id": "b2"}
        with Repo() as r:
            review_marker.start(r.root, slow)  # still running, past 30 minutes
            path = review_marker.mark_path(r.root, slow)
            begun = os.path.getmtime(path) - review_marker.EXPIRY_S - 60
            os.utime(path, (begun, begun))
            self.assertIsNone(self.guard(r, "a.txt"), "its edit hold has expired")
            review_marker.start(r.root, REVIEWER)
            self.assertEqual(os.path.getmtime(path), begun, "flagging keeps its start")
            review_marker.verdict(r.root)  # the new one passes; the slow one, with findings, stops first
            self.assertIn("existed while it ran", review_marker.stop(r.root, slow))
            self.assertIn("existed while it ran", review_marker.stop(r.root, REVIEWER))
            self.assertEqual(fingerprint.recorded(r.root, "reviewed"), "")

    def test_a_stuck_mark_refuses_stamps_until_session_start(self):
        stuck = {"agent_id": "b2"}
        with Repo() as r:
            review_marker.start(r.root, stuck)  # interrupted: its stop never comes
            review_marker.start(r.root, REVIEWER)
            review_marker.verdict(r.root)
            self.assertIn("stuck mark", review_marker.stop(r.root, REVIEWER))
            review_marker.clear(r.root)
            review_marker.start(r.root, REVIEWER)
            review_marker.verdict(r.root)
            self.assertIsNone(review_marker.stop(r.root, REVIEWER))

    def test_a_start_whose_git_fails_still_flags_a_parallel_review(self):
        other = {"agent_id": "b2"}
        with Repo() as r:
            with git_fails(), self.assertRaises(subprocess.CalledProcessError):
                review_marker.start(r.root, other)
            review_marker.start(r.root, REVIEWER)
            review_marker.verdict(r.root)
            self.assertIn("existed while it ran", review_marker.stop(r.root, REVIEWER))
            self.assertIn("git failed at its start: CalledProcessError", review_marker.stop(r.root, other))

    def test_a_later_failed_review_removes_the_stamp(self):
        with Repo() as r:
            review_marker.start(r.root, REVIEWER)
            review_marker.verdict(r.root)
            self.assertIsNone(review_marker.stop(r.root, REVIEWER))
            review_marker.start(r.root, REVIEWER)  # same tree, now with findings
            self.assertIsNotNone(review_marker.stop(r.root, REVIEWER))
            self.assertEqual(fingerprint.recorded(r.root, "reviewed"), "")

    def test_a_stop_that_fails_removes_the_stamp_and_says_so(self):
        with Repo() as r:
            fingerprint.record(r.root, "reviewed", fingerprint.fingerprint(r.root))
            review_marker.start(r.root, REVIEWER)
            review_marker.verdict(r.root)
            with git_fails():
                why = review_marker.stop(r.root, REVIEWER)
            self.assertIn("stop failed (CalledProcessError", why)
            self.assertIn("tree unknown: not recorded: stop failed", self.outcome(r))
            self.assertEqual(fingerprint.recorded(r.root, "reviewed"), "")
            self.assertEqual(os.listdir(review_marker.marks_dir(r.root)), [])

    def test_a_resumed_reviewer_restarts_its_own_mark(self):
        with Repo() as r:
            review_marker.start(r.root, REVIEWER)
            r.write("a.txt", "fixed after findings\n")
            review_marker.start(r.root, REVIEWER)  # SubagentStart fires again on resume
            review_marker.verdict(r.root)
            self.assertIsNone(review_marker.stop(r.root, REVIEWER))
            self.assertEqual(os.listdir(review_marker.marks_dir(r.root)), [])

    def test_an_odd_agent_id_is_not_a_path_and_never_shares_a_mark(self):
        with Repo() as r:
            p = review_marker.mark_path(r.root, {"agent_id": "../../x"})
            self.assertEqual(os.path.dirname(p), review_marker.marks_dir(r.root))
            self.assertTrue(os.path.basename(p).startswith("unknown-"))
            review_marker.start(r.root, {})
            review_marker.start(r.root, {})  # a second reviewer without an id doesn't overwrite the first's mark
            marks = os.listdir(review_marker.marks_dir(r.root))
            self.assertEqual(len(marks), 2)
            review_marker.verdict(r.root)
            self.assertIn("start mark can't be used", review_marker.stop(r.root, {}))
            self.assertEqual(fingerprint.recorded(r.root, "reviewed"), "")
            review_marker.start(r.root, REVIEWER)  # the orphans flag later reviews until a clear
            review_marker.verdict(r.root)
            self.assertIn("existed while it ran", review_marker.stop(r.root, REVIEWER))

    def test_stop_and_clear_wait_for_the_lock(self):
        with Repo() as r:
            review_marker.start(r.root, REVIEWER)
            review_marker.verdict(r.root)
            mark = review_marker.mark_path(r.root, REVIEWER)
            for mode, stdin in (("stop", json.dumps(REVIEWER)), ("clear", "")):
                with review_marker.locked(r.root):
                    p = self.spawn_hook(r, mode, stdin)
                    with self.assertRaises(subprocess.TimeoutExpired):
                        p.wait(timeout=2)
                    self.assertTrue(os.path.exists(mark), f"{mode} didn't act past the lock")
                self.assertEqual((p.wait(timeout=60), p.stderr.read()), (0, ""))
                p.stdout.close()
                p.stderr.close()
                if mode == "stop":
                    self.assertEqual(fingerprint.recorded(r.root, "reviewed"), fingerprint.fingerprint(r.root))
                    review_marker.start(r.root, REVIEWER)  # a mark for clear to remove
            self.assertFalse(os.path.isdir(review_marker.marks_dir(r.root)))

    def run_hook(self, r, mode, stdin):
        args, env = self.hook_call(r, mode)
        return subprocess.run(args, input=stdin, capture_output=True, text=True, env=env, check=False)

    def test_hook_denies_through_stdin_and_fails_open(self):
        with Repo() as r:
            self.assertEqual(self.run_hook(r, "start", json.dumps(REVIEWER)).returncode, 0)
            p = self.run_hook(r, "guard", json.dumps({"tool_input": {"file_path": "a.txt"}, "cwd": r.root}))
            self.assertEqual(json.loads(p.stdout)["hookSpecificOutput"]["permissionDecision"], "deny")
            broken = self.run_hook(r, "guard", "not json")
            self.assertEqual((broken.returncode, broken.stdout), (0, ""))
            self.assertIn("allowed", broken.stderr)
            self.assertEqual(self.run_hook(r, "clear", "").returncode, 0)
            self.assertEqual(self.run_hook(r, "guard", json.dumps({"tool_input": {"file_path": "a.txt"}})).stdout, "")

    def test_a_review_end_to_end_through_the_scripts(self):
        with Repo() as r:
            self.run_hook(r, "start", json.dumps(REVIEWER))
            said = self.run_hook(r, "verdict", "")  # the reviewer's own Bash call
            self.assertEqual((said.returncode, said.stdout), (0, "verdict recorded: nothing open\n"))
            stop = self.run_hook(r, "stop", json.dumps(dict(REVIEWER, last_assistant_message="")))
            self.assertEqual(stop.stderr, "")
            self.assertEqual(fingerprint.recorded(r.root, "reviewed"), fingerprint.fingerprint(r.root))


class CheckReviewed(unittest.TestCase):
    def check(self, r):
        return subprocess.run(
            [sys.executable, os.path.join(HOOKS, "fingerprint.py"), "--check-reviewed"],
            cwd=r.root,
            env=CLEAN_ENV,
            capture_output=True,
            check=False,
        ).returncode

    def test_unreviewed_change_refused_reviewed_one_passes(self):
        with Repo() as r:
            r.write("a.txt", "change\n")
            sh(r.root, "git", "add", "-A")
            self.assertEqual(self.check(r), 1)
            fingerprint.record(r.root, "reviewed", fingerprint.fingerprint(r.root))
            self.assertEqual(self.check(r), 0)

    def test_a_checkpoint_needs_no_review(self):
        with Repo() as r:
            os.makedirs(os.path.join(r.root, "notes"))
            r.write("notes/handoff.md", "where we are\n")
            r.write(".worklog/2026-03-01T000000Z-checkpoint.md", "log\n")
            sh(r.root, "git", "add", "-A")
            self.assertEqual(self.check(r), 0)
            r.write("a.txt", "and code\n")
            sh(r.root, "git", "add", "-A")
            self.assertEqual(self.check(r), 1)

    def staged(self, r, *steps):
        for step in steps:
            sh(r.root, *step)
        sh(r.root, "git", "add", "-A")
        return self.check(r)

    def test_a_file_moved_or_lookalike_is_not_a_checkpoint(self):
        cases = [
            [("git", "mv", "a.txt", ".worklog/2026-03-01T000000Z-x.md")],  # a rename hides the deletion
            [("git", "rm", "-q", "a.txt")],
            [("git", "mv", ".worklog/2026-01-01T000000Z-old.md", ".worklog/2026-01-02T000000Z-old.md")],
            [("cp", "a.txt", ".worklog/2026-01-01T000000Z-old.md")],  # an old entry changed
            [("mkdir", "notes"), ("cp", "a.txt", "notes/handoff.md.bak")],
            [("mkdir", ".worklog-x"), ("cp", "a.txt", ".worklog-x/e.md")],
        ]
        for steps in cases:
            with Repo() as r:
                self.assertEqual(self.staged(r, *steps), 1, steps)


class ReviewerBashGuard(unittest.TestCase):
    def test_allowed(self):
        for c in [
            "./test",
            "./check",
            "git diff HEAD~1",
            "git log --oneline -5",
            "cat README.md",
            "claude plugin validate solution",
            "grep -rn foo solution",
            "python3 -m unittest discover -s tests -q",
            "python3 .claude/hooks/review_marker.py verdict",
        ]:
            self.assertIsNone(reviewer_bash_guard.decide(c), c)

    def test_denied(self):
        for c in [
            "touch x",
            "rm -rf solution",
            "git commit -m x",
            "git checkout -- a",
            "cat a > b",
            "ls; rm x",
            "ls && touch x",
            "cat a | tee b",
            "echo $(rm x)",
            "sed -i s/a/b/ f",
            'python3 -c \'open("x","w")\'',
            "find . -delete",
            "find . -exec rm {} +",
            "git diff --output=x",
            'git diff --out""put=x',
            'find f -name v "-delete"',
            "find . -maxdepth 0 -fls CLAUDE.md",
            'bash -n +n -c "touch x"',
            "python3 -m unittest evil",
            'git log --ext""-diff',
            "git diff --textconv",
            "git -C /repo diff --output=x",
            "git -C /repo commit -m x",
            "python3 .claude/hooks/review_marker.py stop",  # only the verdict, exactly
            "python3 .claude/hooks/review_marker.py clear",
            "python3 .claude/hooks/review_marker.py verdict x",
            "python3 .claude/hooks/fingerprint.py --record",
        ]:
            self.assertIsNotNone(reviewer_bash_guard.decide(c), c)


class FileToolsGuard(unittest.TestCase):
    QUOTED_HEREDOC_COMMIT = "git commit -F - <<'EOF'\nfeat: costs $5, don't (sed) it\nEOF"

    def test_denied(self):
        for c in [
            # sed and awk, wherever they sit in command position
            "sed -n 1p README.md",
            "gsed -i s/a/b/ f",
            "awk '{print $1}' f",
            "/usr/bin/awk 1 f",
            "grep -n x f | sed 1q",
            "ls && sed -n 1p f",
            "ls; awk 1 f",
            "(sed 1q f)",
            "echo $(sed 1q f)",
            "echo `awk 1 f`",
            "xargs sed -i s/a/b/ < list",
            "xargs -n 1 sed 1q",
            "env LC_ALL=C sed 1q f",
            "FOO=1 sed 1q f",
            "find . -name '*.py' -exec sed -i s/a/b/ {} +",
            "bash -c 'sed 1q f'",
            '"sed" 1q f',
            "nohup awk 1 f",
            # after shell keywords, and shells running a string or a heredoc
            "if grep -q x f; then sed -i s/a/b/ f; fi",
            "for f in a b; do sed -i s/x/y/ f; done",
            "! awk 1 f",
            "{ sed 1q f; }",
            "while true; do awk 1 f; done",
            "bash -lc 'sed -i s/a/b/ f'",
            "sh -ec 'awk 1 f'",
            "bash -o pipefail -c 'sed 1q f'",
            "bash <<'EOF'\nsed -i s/a/b/ f\nEOF",
            "bash --norc -c 'sed 1q f'",
            "bash --login -c 'awk 1 f'",
            # inline python and python fed on stdin
            "python3 -c 'print(1)'",
            "python -c pass",
            "python3.8 -Ic pass",
            "python3 -I -c pass",
            "/usr/bin/python3 -B -c pass",
            "python3 -W ignore -c pass",
            "python3 - <<'EOF'\nprint(1)\nEOF",
            "python3 <<EOF\nprint(1)\nEOF",
            "python3 - arg < prog.py",
            "python3 < prog.py",
            "cat prog.py | python3",
            "cat prog.py | python3 -",
            # perl one-liners and in-place edits
            "perl -e 'print 1'",
            "perl -E 'say 1'",
            "perl -pi -e s/a/b/ f",
            "perl -i.bak -pe s/a/b/ f",
            "perl -ne print -i f",
            "perl -le 'print 1'",
            "perl -lne 'print if /x/' f",
            "perl -wle 'print 1'",
            "perl -0pe s/a/b/ f",
            # shell variables
            "echo $HOME",
            'wc -l "$f"',
            "echo ${HOME}",
            "echo $?",
            "echo $1",
            "echo $#",
            "echo $@",
            'git commit -m "costs $5"',
            "cat <<EOF\n$HOME\nEOF",
        ]:
            self.assertIsNotNone(file_tools_guard.decide(c), c)

    def test_allowed(self):
        for c in [
            "./test",
            "./setup",
            "git status",
            "git diff HEAD~1",
            "git log --oneline -5",
            "date -u +%Y-%m-%dT%H%M%SZ",
            "grep -n sed file",
            "grep -rn 'python3 -c' .",
            "ls sed awk",
            "python3 -m unittest discover -s tests -q",
            "python3 .claude/hooks/fingerprint.py --record",
            "python3 -I -B solution/hooks/nsit/main.py Stop < event.json",
            "python3 -I script.py old new",
            "perl script.pl",
            "perl -I lib -w script.pl",
            "perl -Ilib script.pl",
            "command -v sed",
            "command -V gawk",
            "bash -n setup",
            "sh ./setup",
            "bash <<'EOF'\n./test\nEOF",
            "git commit -m 'feat(dev): guard denies sed, awk and python3 -c'",
            'git commit -m "feat(dev): guard denies sed, awk, perl -pi and python3 -c"',
            "git commit -m 'costs $5'",
            "echo '$HOME'",
            "echo $'a\\tb'",
            "echo \\$HOME",
            "echo $(date)",
            "echo $((1 + 2))",
            "echo a$",
            "git -C /Users/Shared/nsit-trials/x status",
            "ls /Users/Shared/nsit-trials",
            "echo cd",
            "git commit -m 'never cd; no FOO=1 prefix'",
            "grep -rn 'cd ' .",
            "./test --cd=x",
            self.QUOTED_HEREDOC_COMMIT,
            "git commit -m \"$(cat <<'EOF'\nfeat: x\n\ncosts $5, use sed (not awk)\nEOF\n)\"",
            "evals/run --scenario evals/scenarios/job1-correction.json --variant a",
            "evals/run --scenario evals/scenarios/job1-correction.json --variant a --no-plugin --dry-run",
            "evals/grade.py evals/results/20261206T131158Z-job1-correction-a-plugin",
            (
                'evals/run --prompt "first turn" --prompt "next turn" --new-session --prompt "again" '
                "--project evals/projects/api-client --allowed-tools Read,Edit --max-turns 10 --max-budget-usd 0.5 "
                "--permission-mode dontAsk --smoke --timeout 300"
            ),
            "gh run list --commit 0123abc --json status,conclusion --jq '.[] | .conclusion'",
            "ls # sed in a comment",
            "echo done > /dev/null 2>&1",
        ]:
            self.assertIsNone(file_tools_guard.decide(c), c)

    def test_cd_and_a_leading_variable_are_denied_with_the_fix(self):
        """The allow rules can't match these, so they stop on a prompt the person has to click (the person's call,
        7 Dec): denied instead, with how to rewrite the command, so the session fixes it itself."""
        for c, kind in [
            ("cd evals && ./run", file_tools_guard.CD),
            ("cd /Users/Shared/nsit-trials/x", file_tools_guard.CD),
            ("git status && cd x", file_tools_guard.CD),
            ("(cd x; ls)", file_tools_guard.CD),
            ("pushd x", file_tools_guard.CD),
            ("bash -c 'cd x && make'", file_tools_guard.CD),
            ("if true; then cd x; fi", file_tools_guard.CD),
            ("CLAUDE_CONFIG_DIR=/abs evals/run --scenario s.json --variant a", file_tools_guard.ENV),
            ("PYTHONPATH=. python3 -m unittest", file_tools_guard.ENV),
            ("ls && FOO=1 ./test", file_tools_guard.ENV),
            ("FOO=1", file_tools_guard.ENV),
            # env and export set a variable the same way (the person's call, 7 Dec: "yes env too")
            ("env FOO=1 ./test", file_tools_guard.ENV),
            ("env -i PATH=/bin ./test", file_tools_guard.ENV),
            ("export FOO=1 && ./test", file_tools_guard.ENV),
            ("export -n BAR FOO=1", file_tools_guard.ENV),
        ]:
            with self.subTest(c=c):
                reason = file_tools_guard.decide(c) or ""
                self.assertIn(f"uses {kind}", reason)
                self.assertIn(file_tools_guard.FIXES[kind], reason)
                self.assertNotIn("Use Read to look at a file", reason, "no file-tools pointer when none is broken")
        for c in ("cd x && sed 1q f", "bash -c 'cd x && sed 1q f'"):  # a shell's string too: each kind gets its fix
            with self.subTest(c=c):
                both = file_tools_guard.decide(c) or ""
                self.assertIn(file_tools_guard.FIXES[file_tools_guard.CD], both)
                self.assertIn("Use Read to look at a file", both)
        for c in ("make VAR=1", "git -c core.pager=cat log -1", "env", "export", "export PATH", "./run --x=1"):
            with self.subTest(allowed=c):
                self.assertIsNone(file_tools_guard.decide(c))

    def test_reason_points_to_the_file_tools(self):
        reason = file_tools_guard.decide("sed -n 1p f")
        self.assertIn("sed", reason or "")
        self.assertIn("Read", reason or "")
        self.assertIn("Grep", reason or "")

    def test_nested_reason_is_said_once(self):
        reason = file_tools_guard.decide("bash -c 'sed 1q f'") or ""
        self.assertEqual(reason.count("File-tools rule"), 1, reason)
        self.assertIn("uses sed.", reason)

    def run_hook(self, stdin):
        return subprocess.run(
            [sys.executable, os.path.join(HOOKS, "file_tools_guard.py")],
            input=stdin,
            capture_output=True,
            text=True,
            check=False,
            env=CLEAN_ENV,
        )

    def test_hook_denies_through_stdin(self):
        p = self.run_hook(json.dumps({"tool_name": "Bash", "tool_input": {"command": "awk 1 f"}}))
        self.assertEqual(p.returncode, 0)
        out = json.loads(p.stdout)["hookSpecificOutput"]
        self.assertEqual(out["permissionDecision"], "deny")
        self.assertEqual(out["hookEventName"], "PreToolUse")

    def test_hook_allows_with_no_output(self):
        p = self.run_hook(json.dumps({"tool_name": "Bash", "tool_input": {"command": "./test"}}))
        self.assertEqual((p.returncode, p.stdout), (0, ""))

    def test_hook_fails_open(self):
        p = self.run_hook("not json")
        self.assertEqual((p.returncode, p.stdout), (0, ""))
        self.assertIn("file_tools_guard crashed", p.stderr)


if __name__ == "__main__":
    unittest.main()
