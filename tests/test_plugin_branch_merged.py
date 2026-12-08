"""`branch-merged:<name>` ends a rule by itself when main holds the branch's own work, by a fast-forward or a merge
commit (the person's call, 7 Dec, replacing "yes A"). A branch with no commits of its own never counts; the plugin
asks only when it can't tell. The proof of a branch's own work is a commit that only the branch reaches, recorded
while the branch is seen outside main (DECISIONS §9)."""

import os

import plugin_support as ps  # noqa: F401  (puts the plugin on the import path)
from nsit import expiry, store
from test_plugin_ending import Base2
from test_plugin_expiry import TODAY, Base, git

UNTIL = "branch-merged:new-orders"


class Repo(Base):
    def repo(self, base="main"):
        git(self.root, "init", "-q")
        git(self.root, "symbolic-ref", "HEAD", "refs/heads/" + base)
        self.commit("a.txt", "one\n")

    def checkout(self, name, new=False):
        git(self.root, "checkout", "-q", *(["-b"] if new else []), name)

    def merge(self, name, ff=False):
        git(self.root, "merge", "-q", "--ff-only" if ff else "--no-ff", *([] if ff else ["-m", "merge"]), name)

    def observe(self, record=None, name="new-orders"):
        """A first sighting (no record) is the one at keep time; later ones bring the record up to date."""
        return expiry.observe_branch(self.root, name, record, new=record is None)

    def check(self, record, until=UNTIL):
        return expiry.check_until(self.root, until, TODAY, record=record)

    def own_work(self):
        """`new-orders` with a commit of its own, seen while it was outside main; main checked out again."""
        self.repo()
        self.checkout("new-orders", new=True)
        self.commit("b.txt", "two\n")
        record = self.observe()
        self.checkout("main")
        return record


class Merged(Repo):
    def test_a_merge_commit_into_main_ends_it(self):
        record = self.own_work()
        self.assertEqual(self.check(record)[0], "not met")
        self.merge("new-orders")
        status, reason = self.check(self.observe(record))
        self.assertEqual(status, "met")
        self.assertEqual(reason, "branch `new-orders` is merged into main")

    def test_the_reason_names_the_branch_it_was_merged_into(self):
        """A real project (8 Dec): the reason said main on a repo whose branch is master."""
        self.repo(base="master")
        self.checkout("new-orders", new=True)
        self.commit("b.txt", "two\n")
        record = self.observe()
        self.checkout("master")
        self.merge("new-orders")
        self.assertEqual(self.check(self.observe(record)), ("met", "branch `new-orders` is merged into master"))

    def test_a_main_branch_name_that_could_break_the_reason_is_not_written(self):
        """Slice 3's landing review (8 Dec): a remote's default branch name went into the reason unchecked."""
        record = self.own_work()
        tip = git(self.root, "rev-parse", "new-orders").strip()
        git(self.root, "update-ref", "refs/remotes/origin/we`ird", tip)
        git(self.root, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/we`ird")
        self.assertEqual(
            self.check(self.observe(record)), ("met", "branch `new-orders` is merged into the main branch")
        )

    def test_a_fast_forward_into_main_ends_it(self):
        record = self.own_work()
        self.merge("new-orders", ff=True)
        self.assertEqual(self.check(self.observe(record))[0], "met")

    def test_a_merged_branch_deleted_afterwards_still_ends_it(self):
        record = self.own_work()
        self.merge("new-orders")
        git(self.root, "branch", "-D", "new-orders")
        self.assertEqual(self.check(self.observe(record))[0], "met")

    def test_a_merge_that_is_only_in_the_remote_copy_of_main_counts(self):
        record = self.own_work()
        tip = git(self.root, "rev-parse", "new-orders")
        git(self.root, "update-ref", "refs/remotes/origin/main", tip)
        self.assertEqual(self.check(self.observe(record))[0], "met")

    def test_the_remotes_default_branch_counts_as_main(self):
        self.repo(base="trunk")
        git(self.root, "update-ref", "refs/remotes/origin/trunk", git(self.root, "rev-parse", "trunk"))
        git(self.root, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/trunk")
        self.checkout("new-orders", new=True)
        self.commit("b.txt", "two\n")
        record = self.observe()
        self.checkout("trunk")
        self.assertEqual(self.check(record)[0], "not met")
        self.merge("new-orders")
        self.assertEqual(self.check(self.observe(record))[0], "met")

    def test_more_commits_after_the_first_sighting_still_end_it_once_merged(self):
        record = self.own_work()
        self.checkout("new-orders")
        self.commit("c.txt", "three\n")
        record = self.observe(record)
        self.checkout("main")
        self.merge("new-orders", ff=True)
        self.assertEqual(self.check(self.observe(record))[0], "met")


class NeverCounts(Repo):
    def test_a_branch_with_no_commits_of_its_own_is_not_merged(self):
        self.repo()
        git(self.root, "branch", "new-orders")
        record = self.observe()
        self.assertIsNone(record["proof"])
        self.assertEqual(self.check(record)[0], "not met")
        self.commit("c.txt", "main moves on\n")
        self.assertEqual(self.check(self.observe(record))[0], "not met")

    def test_merged_into_another_branch_only_is_not_merged(self):
        record = self.own_work()
        self.checkout("develop", new=True)
        self.merge("new-orders")
        self.assertEqual(self.check(self.observe(record))[0], "not met")

    def test_merged_into_what_is_checked_out_is_not_main(self):
        # review of job 2: HEAD counted as a target, so a stacked branch merged into the one above it read as merged
        record = self.own_work()
        self.checkout("stack", new=True)
        self.merge("new-orders")
        self.assertEqual(self.check(self.observe(record))[0], "not met")

    def test_a_branch_cut_from_another_branch_with_no_commits_never_ends_by_itself(self):
        # review of job 2: a base outside main; when the base lands in main the branch has no work of its own there
        self.repo()
        self.checkout("develop", new=True)
        self.commit("d.txt", "develop's work\n")
        git(self.root, "branch", "new-orders")
        record = self.observe()
        self.assertIsNone(record["proof"])
        self.checkout("main")
        self.merge("develop")
        self.assertNotEqual(self.check(self.observe(record))[0], "met")

    def test_the_lower_branch_of_a_stack_is_asked_about_never_ended(self):
        # its commits are reached from the branch above too, so none is its own alone: the plugin can't tell
        self.repo()
        self.checkout("new-orders", new=True)
        self.commit("b.txt", "two\n")
        self.checkout("upper", new=True)
        self.commit("u.txt", "upper\n")
        record = self.observe()
        self.checkout("main")
        self.merge("upper")
        self.assertEqual(self.check(self.observe(record))[0], "ask")

    def test_a_catch_up_merge_and_a_fast_forward_dont_end_an_untouched_branch(self):
        # review of job 2: main fast-forwarded through a branch that had merged main in
        self.repo()
        git(self.root, "branch", "new-orders")
        record = self.observe()
        self.checkout("feature", new=True)
        self.commit("f.txt", "feature\n")
        self.checkout("main")
        self.commit("m.txt", "main moves on\n")
        self.checkout("feature")
        self.merge("main")
        self.checkout("main")
        self.merge("feature", ff=True)
        self.assertEqual(self.check(self.observe(record))[0], "not met")


class ReviewFindings(Repo):
    """The review's findings, each pinned."""

    def test_a_branch_cut_from_a_teammates_namesake_has_no_proof(self):
        # bypass: `*/new-orders` also matched origin/alice/new-orders, so alice's commit read as this branch's work
        self.repo()
        self.checkout("alice", new=True)
        self.commit("b.txt", "alice's work\n")
        git(self.root, "update-ref", "refs/remotes/origin/alice/new-orders", git(self.root, "rev-parse", "HEAD"))
        self.checkout("main")
        git(self.root, "branch", "-D", "alice")
        git(self.root, "branch", "new-orders", "origin/alice/new-orders")
        record = self.observe()
        self.assertIsNone(record["proof"])
        self.merge("origin/alice/new-orders")
        self.assertNotEqual(self.check(self.observe(record))[0], "met")

    def test_a_branch_named_with_its_remote_ends_once_merged(self):
        # bug: the tracked ref itself was never left out, so no proof was ever found
        self.repo()
        self.checkout("feat", new=True)
        self.commit("b.txt", "two\n")
        git(self.root, "update-ref", "refs/remotes/origin/feat", git(self.root, "rev-parse", "HEAD"))
        self.checkout("main")
        git(self.root, "branch", "-D", "feat")
        record = self.observe(name="origin/feat")
        self.assertIsNotNone(record["proof"])
        self.merge("origin/feat")
        record = self.observe(record, name="origin/feat")
        self.assertEqual(self.check(record, until="branch-merged:origin/feat")[0], "met")

    def test_a_catch_up_merge_is_not_work_of_its_own(self):
        # note: a fresh branch that merged main in with --no-ff, then main fast-forwarded to it
        self.repo()
        git(self.root, "branch", "new-orders")
        record = self.observe()
        self.commit("m.txt", "main moves on\n")
        self.checkout("new-orders")
        self.merge("main")
        record = self.observe(record)
        self.assertIsNone(record["proof"])
        self.checkout("main")
        self.merge("new-orders", ff=True)
        self.assertNotEqual(self.check(self.observe(record))[0], "met")

    def test_the_store_keeps_only_a_branch_record(self):
        # note: the store never trusts its caller
        root = self.root
        store.write_file(os.path.join(root, store.STATE_FILE), '{"rules": {"r1": {"until": "x"}}}\n')
        ok = {"seen": "a" * 40, "proof": None, "outside": False}
        self.assertIn("r1", store.set_branch(root, "r1", ok))
        for bad in ({"seen": "--all", "proof": None, "outside": False}, {"seen": "a" * 40}, "x"):
            with self.subTest(bad=bad):
                self.assertIn("not kept", store.set_branch(root, "r1", bad))
        self.assertEqual(store.read_state(root)["rules"]["r1"]["branch"], ok)


class CantTell(Repo):
    def test_no_main_to_check_against_is_asked_about(self):
        self.repo(base="trunk")
        self.checkout("new-orders", new=True)
        self.commit("b.txt", "two\n")
        status, what = self.check(self.observe())
        self.assertEqual(status, "ask")
        self.assertIn("new-orders", what)

    def test_a_branch_gone_with_nothing_recorded_is_asked_about(self):
        self.repo()
        self.assertEqual(self.check(None)[0], "ask")

    def test_a_branch_gone_unmerged_is_asked_about(self):
        # deleted unmerged, or squash- or rebase-merged: its own commit never reached main
        record = self.own_work()
        git(self.root, "branch", "-D", "new-orders")
        self.assertEqual(self.check(self.observe(record))[0], "ask")

    def test_a_branch_gone_whose_proof_commit_isnt_in_this_clone_is_asked_about(self):
        # landing review: a record shared through a committed .claude/, or a proof commit pruned after `branch -D`,
        # names a commit this clone lacks; git can tell it isn't in main, so the rule is asked about, never silent
        record = self.own_work()
        git(self.root, "branch", "-D", "new-orders")
        record = dict(record, proof="0" * 39 + "1")
        self.assertEqual(self.check(record)[0], "ask")

    def test_a_lost_record_with_the_tip_in_main_is_asked_about_and_not_started_again(self):
        record = self.own_work()
        self.merge("new-orders")
        self.assertEqual(self.check(None)[0], "ask")
        self.assertEqual(record["proof"], git(self.root, "rev-parse", "new-orders"))
        # a later sighting can't start a record for a tip already in main: a fresh branch or one merged unseen
        self.assertIsNone(expiry.observe_branch(self.root, "new-orders", None))
        self.assertEqual(self.check(expiry.observe_branch(self.root, "new-orders", None))[0], "ask")

    def test_a_tip_that_moved_into_main_unseen_is_asked_about(self):
        self.repo()
        git(self.root, "branch", "new-orders")
        record = self.observe()
        self.checkout("new-orders")
        self.commit("b.txt", "two\n")
        self.checkout("main")
        self.merge("new-orders", ff=True)  # committed and merged with no sighting between
        self.assertEqual(self.check(self.observe(record))[0], "ask")

    def test_outside_a_repo_it_cant_be_told(self):
        self.assertEqual(self.check(None)[0], "unknown")
        self.assertIsNone(self.observe())


class Record(Repo):
    def test_the_record_holds_commit_ids_only(self):
        record = self.own_work()
        self.assertEqual(set(record), {"seen", "proof", "outside"})
        for sha in (record["seen"], record["proof"]):
            self.assertRegex(sha, r"\A[0-9a-f]{40}([0-9a-f]{24})?\Z")
        self.assertIs(record["outside"], True)

    def test_a_bad_record_is_read_as_none(self):
        self.repo()
        for bad in ({"seen": "not a sha"}, {"proof": "x" * 40}, ["a"], "a"):
            with self.subTest(bad=bad):
                self.assertEqual(self.check(bad)[0], "ask")


class Hooks(Base2):
    """Through the hooks: the Stop hook records the branch's work each turn, and session start ends the rule."""

    PROMPT = "Use /legacy/orders/ for order calls until the new-orders branch is merged: the new service ships with it."

    def setUp(self):
        super().setUp()
        for args in (("init", "-q"), ("symbolic-ref", "HEAD", "refs/heads/main")):
            git(self.project, *args)
        self.commit("first")

    def commit(self, name):
        self.write(f"{name}.txt", name + "\n")
        git(self.project, "add", "-A", ":!.claude")
        git(self.project, "commit", "-q", "-m", name)

    def keep_until_merged(self, extra=""):
        self.prompt(FORBID_AND + self.PROMPT if extra else self.PROMPT)
        self.stop(
            f'Done.\n<nsit add scope="shop/**" until="{UNTIL}"{extra}>Order calls use /legacy/orders/ | why: the new '
            "service ships with new-orders</nsit>"
        )
        return self.state()["rules"]["r1"]

    def test_kept_while_the_branch_has_work_then_merged_the_rule_ends_by_itself_and_stops_blocking(self):
        git(self.project, "checkout", "-q", "-b", "new-orders")
        self.commit("work")
        git(self.project, "checkout", "-q", "main")
        entry = self.keep_until_merged(' guard="Bash(make deploy*)"')
        self.assertIsNotNone(entry["branch"]["proof"])
        self.assertIn("deny", self.bash("make deploy")[1])
        git(self.project, "merge", "-q", "--no-ff", "-m", "merge", "new-orders")
        _, out, _ = self.start()
        self.assertIn("rule r1 has ended (branch `new-orders` is merged into main)", out)
        self.assertIn("because: branch `new-orders` is merged into main", self.retired())
        self.assertQuiet(self.bash("make deploy"))

    def test_work_done_after_the_rule_was_kept_is_seen_at_a_later_stop(self):
        git(self.project, "branch", "new-orders")
        entry = self.keep_until_merged()
        self.assertIsNone(entry["branch"]["proof"])
        git(self.project, "checkout", "-q", "new-orders")
        self.commit("work")
        self.prompt("Add a docstring to the orders module.", prompt_id="p2")
        self.stop("Added it.", prompt_id="p2")
        self.assertIsNotNone(self.state()["rules"]["r1"]["branch"]["proof"])
        git(self.project, "checkout", "-q", "main")
        git(self.project, "merge", "-q", "--ff-only", "new-orders")
        self.start()
        self.assertIn("because: branch `new-orders` is merged into main", self.retired())

    def test_a_fresh_branch_keeps_the_rule_quietly(self):
        git(self.project, "branch", "new-orders")
        self.keep_until_merged()
        self.commit("main moves on")
        _, out, _ = self.start()
        self.assertNotIn("r1", out)
        self.assertIn("r1", self.state()["rules"])


FORBID_AND = "Don't run make deploy here, ever: it ships to production. "


if __name__ == "__main__":
    import unittest

    unittest.main()
