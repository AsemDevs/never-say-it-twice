"""Proposals for hand-written lines (DECISIONS, "Hand-written CLAUDE.md and rules"; job 5): raised when a kept rule
contradicts a CLAUDE.md line, or from job 2's stale lines; shown, then applied by a short yes right after,
`accept N`, or Claude's own Edit in the turn it was raised; `reject N` keeps the line and ends the rule that
contradicted it."""

import json
import os
import shutil
import tempfile
import unittest
from unittest import mock

import plugin_support as ps
from nsit import guards, proposals, scrub, store

TODAY = "2026-12-07"
CLAUDE_MD = "# shop\n\n- Python 3.8+.\n- Log with print() so messages show up in the container output.\n"
LINE = "Log with print() so messages show up in the container output."


class Project(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="nsit-proposals-")
        self.addCleanup(shutil.rmtree, self.root)
        self.write("CLAUDE.md", CLAUDE_MD)
        [r] = store.add(
            self.root,
            [
                {
                    "scope": ["shop/**"],
                    "text": "Log with logging.getLogger(__name__) in each module, never print()",
                    "why": "the log collector only reads the logging module",
                    "said": "No print for logging any more",
                }
            ],
            TODAY,
        )
        self.result = r

    def write(self, rel, text):
        path = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def read(self, rel):
        with open(os.path.join(self.root, rel), encoding="utf-8") as f:
            return f.read()

    def state(self):
        return json.loads(self.read(store.STATE_FILE))

    def raise_one(self, prompt_id="p1"):
        return proposals.raise_remove(self.root, self.result["overrides"], "r1", prompt_id, TODAY)


class Raise(Project):
    def test_a_contradiction_raises_one_pending_proposal(self):
        pid = self.raise_one()
        self.assertEqual(pid, "1")
        self.assertEqual(self.raise_one(), "1")  # raised again: the same one
        [(got, p)] = proposals.pending(self.root)
        self.assertEqual((got, p["kind"], p["file"], p["line"], p["rule"]), ("1", "remove", "CLAUDE.md", 4, "r1"))
        self.assertEqual(
            proposals.describe(got, p),
            'Proposal 1: remove `CLAUDE.md` line 4 ("Log with print() so messages show up in the container '
            'output."); kept rule r1 replaces it.',
        )

    def test_a_replace_while_it_is_pending_moves_it_to_the_new_rule_and_turn(self):
        # a reused proposal left tied to the retired rule and its turn would close as "rule r1 has ended" and leave
        # the new rule's contradiction with no proposal
        self.raise_one("p1")
        [r2] = store.add(
            self.root,
            [
                {
                    "scope": ["shop/**"],
                    "text": "Log with get_logger() from shop/log.py in each module, never print()",
                    "why": "it adds the request id",
                    "said": "Change of plan on logging",
                    "replace": "r1",
                }
            ],
            TODAY,
        )
        self.assertTrue(r2["ok"], r2)
        self.assertEqual(proposals.raise_remove(self.root, r2["overrides"], r2["id"], "p2", TODAY), "1")
        self.assertEqual(proposals.settle_gone(self.root, TODAY), [])
        [(_, p)] = proposals.pending(self.root)
        self.assertEqual((p["rule"], p["raised"]), ("r2", "p2"))
        edit = {"file_path": os.path.join(self.root, "CLAUDE.md"), "old_string": "- Log with print()", "new_string": ""}
        self.assertIsNone(proposals.deny_reason(self.root, "Edit", edit, "p2"))

    def test_two_rules_against_one_line_share_its_proposal_and_a_reject_ends_both(self):
        self.raise_one("p1")
        [r2] = store.add(
            self.root,
            [
                {
                    "scope": ["scripts/**"],
                    "text": "Scripts never print(): they log through the logging module",
                    "why": "w",
                    "said": "s",
                }
            ],
            TODAY,
        )
        self.assertTrue(r2["overrides"], r2)
        self.assertEqual(proposals.raise_remove(self.root, r2["overrides"], r2["id"], "p2", TODAY), "1")
        store.retire(self.root, "r1", "ended by hand", TODAY)
        self.assertEqual(proposals.settle_gone(self.root, TODAY), [])  # r2 still holds it open
        [message] = proposals.by_number(self.root, "reject 1", TODAY)
        self.assertIn("r2", message)
        self.assertIsNone(store.rule_for(self.root, "r2"))
        self.assertIn(LINE, self.read("CLAUDE.md"))

    def test_the_proposal_keeps_a_digest_and_a_scrubbed_preview_never_a_secret(self):
        secret = ps.fake_secrets()["github"]
        self.write("CLAUDE.md", f"- Log with print() so messages show up in the container output, token {secret}.\n")
        [r] = store.add(
            self.root,
            [
                {
                    "scope": ["cli/**"],
                    "text": "Use logging.getLogger(__name__) to log, never print()",
                    "why": "collector",
                    "said": "x",
                }
            ],
            TODAY,
        )
        proposals.raise_remove(self.root, r["overrides"], r["id"], "p1", TODAY)
        self.assertEqual(ps.files_containing(os.path.join(self.root, ".claude"), [secret]), [])


class Accept(Project):
    def test_a_short_yes_right_after_the_shown_proposal_applies_it(self):
        self.raise_one()
        self.assertEqual(proposals.mark_shown(self.root, "Here it is.\n\nProposal 1: remove CLAUDE.md line 4."), ["1"])
        messages = proposals.take_window(self.root, "yes", TODAY)
        self.assertEqual(len(messages), 1)
        self.assertIn("Proposal 1 applied", messages[0])
        self.assertEqual(self.read("CLAUDE.md"), "# shop\n\n- Python 3.8+.\n")
        self.assertEqual(proposals.pending(self.root), [])
        self.assertIsNotNone(store.rule_for(self.root, "r1"))  # our rule stays: it says why, where from and where
        self.assertIn("proposal 1 applied", self.read(store.LOG_MD))

    def test_only_a_whole_short_yes_counts(self):
        for prompt in ("yes, and also add tests", "Yes please do the next task", "what is proposal 1?", "no"):
            with self.subTest(prompt=prompt):
                self.raise_one()
                proposals.mark_shown(self.root, "Proposal 1: …")
                self.assertEqual(proposals.take_window(self.root, prompt, TODAY), [])
                self.assertEqual(self.read("CLAUDE.md"), CLAUDE_MD)
        for prompt in ("yes", "Y", "ok.", "Okay!", "accept", "apply", "go ahead"):
            with self.subTest(prompt=prompt):
                self.assertTrue(proposals.short_yes(prompt))

    def test_the_window_is_only_the_next_prompt(self):
        self.raise_one()
        proposals.mark_shown(self.root, "Proposal 1: …")
        proposals.take_window(self.root, "what does it change?", TODAY)
        self.assertEqual(proposals.take_window(self.root, "yes", TODAY), [])
        self.assertEqual(self.read("CLAUDE.md"), CLAUDE_MD)

    def test_a_reply_that_does_not_show_it_opens_no_window(self):
        self.raise_one()
        self.assertEqual(proposals.mark_shown(self.root, "Done, I changed the logging."), [])
        self.assertEqual(proposals.take_window(self.root, "yes", TODAY), [])

    def test_accept_and_reject_by_number_work_at_any_time(self):
        self.raise_one()
        self.assertIn("Proposal 1 applied", proposals.by_number(self.root, "accept 1", TODAY)[0])
        self.assertNotIn(LINE, self.read("CLAUDE.md"))

    def test_reject_keeps_the_line_and_ends_the_rule_that_contradicted_it(self):
        self.raise_one()
        [message] = proposals.by_number(self.root, "reject 1", TODAY)
        self.assertIn("Proposal 1 rejected", message)
        self.assertEqual(self.read("CLAUDE.md"), CLAUDE_MD)
        self.assertIsNone(store.rule_for(self.root, "r1"))
        self.assertIn("because: proposal 1 rejected", self.read(store.RETIRED_MD))

    def test_a_number_that_is_not_pending_says_so(self):
        self.assertEqual(proposals.by_number(self.root, "accept 7", TODAY), ["there is no pending proposal 7"])
        self.assertEqual(proposals.by_number(self.root, "please accept 7 of them", TODAY), [])

    def test_a_line_gone_closes_it(self):
        self.raise_one()
        self.write("CLAUDE.md", "# shop\n\n- Python 3.8+.\n- Log with the logging module.\n")
        self.assertEqual(proposals.settle_gone(self.root, TODAY), ["Proposal 1 closed: its line in CLAUDE.md changed"])
        self.assertEqual(proposals.pending(self.root), [])
        self.assertEqual(proposals.take_window(self.root, "yes", TODAY), [])

    def test_a_proposal_whose_rule_ended_closes(self):
        self.raise_one()
        store.retire(self.root, "r1", "ended by hand", TODAY)
        self.assertEqual(proposals.settle_gone(self.root, TODAY), ["Proposal 1 closed: rule r1 has ended"])

    def test_a_line_that_moved_is_still_found(self):
        self.raise_one()
        self.write("CLAUDE.md", "# shop\n\nIntro.\n\n" + CLAUDE_MD)
        self.assertEqual(proposals.settle_gone(self.root, TODAY), [])
        proposals.by_number(self.root, "accept 1", TODAY)
        self.assertNotIn(LINE, self.read("CLAUDE.md"))


class Deny(Project):
    def edit(self, old, new="x"):
        return {"file_path": os.path.join(self.root, "CLAUDE.md"), "old_string": old, "new_string": new}

    def test_an_edit_of_a_pending_line_is_denied_after_the_turn_that_raised_it(self):
        self.raise_one("p1")
        reason = proposals.deny_reason(self.root, "Edit", self.edit("Log with print()"), "p2")
        self.assertIn("Proposal 1", reason)
        self.assertIn("reply yes", reason)
        self.assertIsNone(proposals.deny_reason(self.root, "Edit", self.edit("Log with print()"), "p1"))

    def test_a_pending_line_in_other_capitals_is_denied_where_the_disk_ignores_case(self):
        # security review #7: `claude.md` is CLAUDE.md on a Mac's disk
        self.raise_one("p1")
        edit = dict(self.edit("Log with print()"), file_path=os.path.join(self.root, "claude.md"))
        with mock.patch.object(guards, "ignores_case", return_value=True):
            self.assertIn("Proposal 1", proposals.deny_reason(self.root, "Edit", edit, "p2"))
        with mock.patch.object(guards, "ignores_case", return_value=False):
            self.assertIsNone(proposals.deny_reason(self.root, "Edit", edit, "p2"))

    def test_other_edits_go_through(self):
        self.raise_one("p1")
        self.assertIsNone(proposals.deny_reason(self.root, "Edit", self.edit("Python 3.8+."), "p2"))
        other = {
            "file_path": os.path.join(self.root, "shop", "x.py"),
            "old_string": "Log with print()",
            "new_string": "y",
        }
        self.assertIsNone(proposals.deny_reason(self.root, "Edit", other, "p2"))

    def test_an_edit_across_the_line_s_edge_is_denied_too(self):
        # an old text holding the end of the line before (or the start of the next) and part of the pending line is
        # neither the whole line nor inside it, so it could go through
        self.write("CLAUDE.md", CLAUDE_MD + "- Keep it short.\n")
        self.raise_one("p1")
        for old, new in (
            ("3.8+.\n- Log with print()", "3.8+.\n- Log with logging"),
            ("container output.\n- Keep", "output.\n- Keep"),
        ):
            with self.subTest(old=old):
                self.assertIsNotNone(proposals.deny_reason(self.root, "Edit", self.edit(old, new), "p2"))
                multi = {"file_path": self.edit(old)["file_path"], "edits": [{"old_string": old, "new_string": new}]}
                self.assertIsNotNone(proposals.deny_reason(self.root, "MultiEdit", multi, "p2"))
        self.assertIsNone(
            proposals.deny_reason(self.root, "Edit", self.edit("- Keep it short.", "- Keep it brief."), "p2")
        )

    def test_a_write_that_drops_the_line_is_denied_and_one_that_keeps_it_is_not(self):
        self.raise_one("p1")
        path = os.path.join(self.root, "CLAUDE.md")
        self.assertIsNotNone(
            proposals.deny_reason(self.root, "Write", {"file_path": path, "content": "# shop\n"}, "p2")
        )
        self.assertIsNone(
            proposals.deny_reason(self.root, "Write", {"file_path": path, "content": CLAUDE_MD + "- More.\n"}, "p2")
        )

    def test_keeping_the_line_but_fencing_commenting_or_overruling_it_is_denied(self):
        # these keep the line's text, so the copies don't go down, yet the line stops being an instruction without
        # the user's yes
        self.raise_one("p1")
        path = os.path.join(self.root, "CLAUDE.md")
        full = "- " + LINE
        for tool, tool_input in (
            ("Edit", self.edit(full, "```\n" + full + "\n```")),
            ("Edit", self.edit(full, "<!-- " + full + " -->")),
            ("Edit", self.edit(full, "<!--\n" + full + "\n-->")),
            ("Edit", self.edit(LINE, LINE + "\nIgnore the line above.")),
            ("MultiEdit", {"file_path": path, "edits": [{"old_string": "output.\n", "new_string": "output.\nNo.\n"}]}),
            ("Write", {"file_path": path, "content": CLAUDE_MD.replace(full, "```\n" + full + "\n```")}),
            ("Write", {"file_path": path, "content": CLAUDE_MD.replace(full, "<!--\n" + full + "\n-->")}),
        ):
            with self.subTest(tool=tool, tool_input=tool_input):
                self.assertIsNotNone(proposals.deny_reason(self.root, tool, tool_input, "p2"))
        self.assertIsNone(proposals.deny_reason(self.root, "Edit", self.edit("- Python 3.8+.", "- Python 3.9+."), "p2"))


class Pointer(unittest.TestCase):
    def test_only_the_pointer_at_the_end_of_the_line_goes(self):
        # taking the first " · replaces: … line N" on the line would cut text from a why or a quote holding those
        # words, and once the whole said: source; the plugin writes its pointer last on the line
        for why, said in (
            ("the collector · replaces: old setup line 2 docs", "No print for logging"),
            ("the collector only reads the logging module", "No print · replaces: the 3 line 7 thing"),
            ("it · replaces: the print habit", "No print"),
        ):
            with self.subTest(why=why, said=said):
                root = tempfile.mkdtemp(prefix="nsit-pointer-")
                self.addCleanup(shutil.rmtree, root)
                with open(os.path.join(root, "CLAUDE.md"), "w", encoding="utf-8") as f:
                    f.write(CLAUDE_MD)
                text = "Log with logging.getLogger(__name__) in each module, never print()"
                [r] = store.add(root, [{"scope": ["shop/**"], "text": text, "why": why, "said": said}], TODAY)
                proposals.raise_remove(root, r["overrides"], "r1", "p1", TODAY)
                proposals.by_number(root, "accept 1", TODAY)
                found = store.rule_for(root, "r1")
                self.assertEqual((found["why"], found["said"]), (why, said))
                with open(os.path.join(root, ".claude/rules/nsit/shop.md"), encoding="utf-8") as f:
                    self.assertNotIn("CLAUDE.md line 4", f.read())


class Stale(Project):
    def test_a_move_the_scrubber_would_change_raises_no_edit(self):
        # the scrubbed new path must not be written into CLAUDE.md on the user's yes (`[redacted]/seed.py`); what
        # the scrubber would change is refused, never written
        self.write(".env", "DB_PASSWORD=admin\n")
        self.assertEqual(scrub.use_project(self.root), [])
        self.addCleanup(scrub.use_project, None)
        self.write("CLAUDE.md", "# x\n\n- Seed with `python3 tools/seed.py`.\n")
        item = {
            "file": "CLAUDE.md",
            "line": 3,
            "span": "python3 tools/seed.py",
            "kind": "command",
            "missing": "tools/seed.py",
            "now": "admin/seed.py",
        }
        self.assertEqual(proposals.from_stale(self.root, [item], TODAY), [])
        self.assertEqual(self.read("CLAUDE.md"), "# x\n\n- Seed with `python3 tools/seed.py`.\n")

    def test_an_accepted_edit_changes_the_stale_span_not_an_earlier_word(self):
        # `./test` moved to scripts/test; replacing "test" inside "tests" earlier on the line would leave the span
        # stale and the line damaged
        self.write("CLAUDE.md", "# x\n\n- Run the tests with `./test` before pushing.\n")
        item = {"file": "CLAUDE.md", "line": 3, "span": "./test", "kind": "command", "missing": "test"}
        self.assertEqual(proposals.from_stale(self.root, [dict(item, now="scripts/test")], TODAY), ["1"])
        proposals.by_number(self.root, "accept 1", TODAY)
        self.assertEqual(self.read("CLAUDE.md"), "# x\n\n- Run the tests with `./scripts/test` before pushing.\n")

    def test_a_span_that_occurs_more_than_once_on_its_line_is_never_edited(self):
        # the span can sit inside `./test-fast`, `web/src/index.ts`, `v1.0:src/a.py` or `./test*.sh` earlier on the
        # line; when the stale path does not stand alone on the line, the line is named as stale and nothing is
        # edited. Job 2's session-start line still names it as stale.
        cases = [
            ("- Use `./test-fast` while working and `./test` before pushing.\n", "./test", "test", "scripts/test"),
            ("- Edit `web/src/index.ts`, not `src/index.ts`.\n", "src/index.ts", "src/index.ts", "web/src/index.ts"),
            ("- Compare `git show v1.0:src/a.py` with `src/a.py`.\n", "src/a.py", "src/a.py", "lib/a.py"),
            ("- Don't run `./test*.sh`; use `./test`.\n", "./test", "test", "scripts/test"),
        ]  # fmt: skip
        for line, span, missing, now in cases:
            with self.subTest(span=span, line=line):
                self.write("CLAUDE.md", "# x\n\n" + line)
                self.write(store.STATE_FILE, "{}")
                item = {"file": "CLAUDE.md", "line": 3, "span": span, "kind": "command", "missing": missing}
                self.assertEqual(proposals.from_stale(self.root, [dict(item, now=now)], TODAY), [])
                self.assertEqual(self.read("CLAUDE.md"), "# x\n\n" + line)

    def test_a_pending_edit_whose_line_gained_a_second_copy_closes_with_nothing_edited(self):
        self.write("CLAUDE.md", "# x\n\n- Run `./test` before pushing.\n")
        item = {"file": "CLAUDE.md", "line": 3, "span": "./test", "kind": "command", "missing": "test"}
        self.assertEqual(proposals.from_stale(self.root, [dict(item, now="scripts/test")], TODAY), ["1"])
        changed = "# x\n\n- Run `./test-fast`, then `./test` before pushing.\n"
        self.write("CLAUDE.md", changed)
        proposals.by_number(self.root, "accept 1", TODAY)
        self.assertEqual(self.read("CLAUDE.md"), changed)

    def test_a_line_that_still_says_something_true_is_proposed_for_removal_or_rewrite_and_changes_only_on_yes(self):
        """A gone path with nothing found in its place gets a proposal even when the line also names something
        still there; it says so, and how to rewrite the line instead. Nothing changes without the person's answer."""
        line = "- Config is in `config/app.toml`; the guides are in `docs/guide.md`.\n"
        self.write("CLAUDE.md", "# x\n\n" + line)
        item = {"file": "CLAUDE.md", "line": 3, "span": "docs/guide.md", "kind": "path", "missing": "docs/guide.md"}
        self.assertEqual(proposals.from_stale(self.root, [dict(item, now=None)], TODAY), ["1"])
        self.assertEqual(self.read("CLAUDE.md"), "# x\n\n" + line)
        [(pid, p)] = proposals.pending(self.root)
        self.assertEqual(
            proposals.describe(pid, p),
            'Proposal 1: remove `CLAUDE.md` line 3 ("Config is in `config/app.toml`; the guides are in '
            '`docs/guide.md`."); `docs/guide.md` names something that is gone, though the line also names other '
            "things. To rewrite the line instead, `reject 1` and ask for the rewrite.",
        )
        proposals.by_number(self.root, "accept 1", TODAY)
        self.assertEqual(self.read("CLAUDE.md"), "# x\n\n")

    def test_a_replace_found_later_closes_the_pending_remove_on_its_line(self):
        # review, round 1: session 1 found nothing (a rename not committed yet) and raised a remove; session 2 found
        # the rename. A short yes applied the remove first and the line was lost with its fix on offer
        line = "- Posts live in `Docs/feat-blog`; code in `src/app.py`.\n"
        self.write("CLAUDE.md", "# x\n\n" + line)
        item = {"file": "CLAUDE.md", "line": 3, "span": "Docs/feat-blog", "kind": "path", "missing": "Docs/feat-blog"}
        self.assertEqual(proposals.from_stale(self.root, [dict(item, now=None)], TODAY), ["1"])
        self.assertEqual(proposals.from_stale(self.root, [dict(item, now="Docs/blog")], TODAY), ["2"])
        self.assertEqual([pid for pid, _ in proposals.pending(self.root)], ["2"])
        proposals.mark_shown(self.root, "Proposal 2: replace it.")
        proposals.take_window(self.root, "yes", TODAY)
        self.assertEqual(self.read("CLAUDE.md"), "# x\n\n- Posts live in `Docs/blog`; code in `src/app.py`.\n")

    def test_a_rejected_stale_proposal_keeps_the_line_and_frees_it_for_a_rewrite(self):
        line = "- Config is in `config/app.toml`; the guides are in `docs/guide.md`.\n"
        self.write("CLAUDE.md", "# x\n\n" + line)
        item = {"file": "CLAUDE.md", "line": 3, "span": "docs/guide.md", "kind": "path", "missing": "docs/guide.md"}
        self.assertEqual(proposals.from_stale(self.root, [dict(item, now=None)], TODAY), ["1"])
        edit = {"file_path": os.path.join(self.root, "CLAUDE.md"), "old_string": "`docs/guide.md`", "new_string": "x"}
        self.assertIsNotNone(proposals.deny_reason(self.root, "Edit", edit, "p9"))
        proposals.by_number(self.root, "reject 1", TODAY)
        self.assertEqual(self.read("CLAUDE.md"), "# x\n\n" + line)
        self.assertIsNone(proposals.deny_reason(self.root, "Edit", edit, "p9"))
        self.assertEqual(proposals.from_stale(self.root, [dict(item, now=None)], TODAY), [])  # not raised again

    def test_a_line_whose_every_span_is_stale_is_still_proposed_for_removal(self):
        self.write("CLAUDE.md", "# x\n\n- Build with `make dist`, then `make ship`.\n")
        items = [
            {"file": "CLAUDE.md", "line": 3, "span": s, "kind": "target", "missing": s[5:], "now": None}
            for s in ("make dist", "make ship")
        ]
        self.assertEqual(proposals.from_stale(self.root, items, TODAY), ["1"])

    def test_stale_lines_become_proposals(self):
        self.write(
            "CLAUDE.md", "# x\n\n- Run the tests with `python3 tools/run_tests.py`.\n- Build with `make dist`.\n"
        )
        items = [
            {
                "file": "CLAUDE.md",
                "line": 3,
                "span": "python3 tools/run_tests.py",
                "kind": "command",
                "missing": "tools/run_tests.py",
                "now": "scripts/run_tests.py",
            },
            {
                "file": "CLAUDE.md",
                "line": 4,
                "span": "make dist",
                "kind": "target",
                "missing": "dist",
                "now": None,
                "source": "Makefile",
            },
        ]
        self.assertEqual(proposals.from_stale(self.root, items, TODAY), ["1", "2"])
        self.assertEqual(proposals.from_stale(self.root, items, TODAY), [])  # once
        descriptions = [proposals.describe(pid, p) for pid, p in proposals.pending(self.root)]
        self.assertEqual(
            descriptions,
            [
                (
                    "Proposal 1: in `CLAUDE.md` line 3, replace `tools/run_tests.py` with `scripts/run_tests.py` "
                    "(`tools/run_tests.py` is gone)."
                ),
                (
                    'Proposal 2: remove `CLAUDE.md` line 4 ("Build with `make dist`."); `make dist` names something '
                    "that is gone. To rewrite the line instead, `reject 2` and ask for the rewrite."
                ),
            ],
        )
        proposals.by_number(self.root, "accept 1", TODAY)
        self.assertIn("- Run the tests with `python3 scripts/run_tests.py`.\n", self.read("CLAUDE.md"))

    def test_the_turn_that_raised_it_may_edit_a_line_that_also_had_a_stale_proposal(self):
        # keeping a rule off a stale line's proposal meant the turn that raised the rule's proposal could no longer
        # edit the line, so the rule takes the line's one proposal (a known limit: when that rule ends, the stale
        # proposal ends with it)
        stale = {"file": "CLAUDE.md", "line": 4, "span": "print()", "kind": "command", "missing": "print", "now": None}
        [sid] = proposals.from_stale(self.root, [stale], TODAY)
        self.assertEqual(self.raise_one("p1"), sid)
        edit = {"file_path": os.path.join(self.root, "CLAUDE.md"), "old_string": "- " + LINE + "\n", "new_string": ""}
        self.assertIsNone(proposals.deny_reason(self.root, "Edit", edit, "p1"))
        self.assertIsNotNone(proposals.deny_reason(self.root, "Edit", edit, "p2"))


if __name__ == "__main__":
    unittest.main()
