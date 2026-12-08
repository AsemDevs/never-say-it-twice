"""Task rules (job 3): a rule for a kind of work wherever it lands. The tag's `task` cue words, the rule's own file
outside `.claude/rules/` (nothing loads it at launch), project.md's pointer naming only the task and the file, and
UserPromptSubmit bringing the rule in when the prompt holds a cue word."""

import json
import os

import plugin_support as ps
from nsit import store, tags
from test_plugin_hooks import Base

RULE = "Send every export through exporting.write_rows(), which masks customer emails"
WHY = "auditors flagged a raw dump"
TASK_TAG = f'<nsit add task="export, csv, json">{RULE} | why: {WHY}</nsit>'
CORRECTION = "Whenever you write an export, CSV or JSON, in any folder, go through exporting.write_rows(). Redo it."


class Parse(Base):
    def test_a_task_rules_why_ends_at_its_source_said_or_learned(self):
        # the why comes into context with the rule: a lesson's source line is not part of it
        path = os.path.join(self.project, store.TASKS_FILE)
        os.makedirs(os.path.dirname(path))
        with open(path, "w", encoding="utf-8") as f:
            f.write(
                "# Task rules\n\n"
                f'- {RULE}\n  why: {WHY} · said: "go through write_rows()" (Dana Reyes, 2026-12-07)\n'
                "  applies when: export, csv\n  <!-- nsit:r1 -->\n\n"
                "- Run the migrations with make migrate, not alembic upgrade.\n"
                "  why: alembic skips the seed step · learned from a failure: `alembic upgrade head` failed, "
                "`make migrate` worked (2026-12-07) · until: the seed step moves\n"
                "  applies when: migration\n  <!-- nsit:r2 -->\n"
            )
        whys = {r["id"]: r["why"] for r in store.task_rules(self.project)}
        self.assertEqual(whys, {"r1": WHY, "r2": "alembic skips the seed step"})

    def test_a_task_tag_has_cue_words_and_applies_everywhere(self):
        adds, _, rejects = tags.parse_all("Done.\n" + TASK_TAG)
        self.assertEqual(rejects, [])
        self.assertEqual(adds[0]["task"], ["export", "csv", "json"])
        self.assertEqual(adds[0]["scope"], ["*"])

    def test_an_empty_scope_next_to_a_task_or_moment_means_everywhere(self):
        """Job 3 b: a good task rule can come as task="…" scope="", and refusing it for the empty scope would lose
        the rule."""
        for attrs in ('task="charge, refund" scope=""', 'task="charge, refund" scope=" "', 'scope="" task="refund"'):
            with self.subTest(attrs=attrs):
                adds, _, rejects = tags.parse_all(f"Done.\n<nsit add {attrs} >{RULE} | why: {WHY}</nsit>")
                self.assertEqual(rejects, [])
                self.assertEqual(adds[0]["scope"], ["*"])
        adds, _, rejects = tags.parse_all(f'Done.\n<nsit add moment="stop" scope="">{RULE} | why: {WHY}</nsit>')
        self.assertEqual((rejects, adds[0]["scope"], adds[0]["moment"]), ([], ["*"], "stop"))

    def test_an_empty_scope_alone_or_with_bad_cue_words_is_still_refused(self):
        for attrs, reason in (
            ('scope=""', "unsafe or empty scope"),
            ('task="" scope=""', "unusable task cue words"),
            ('task="a; rm" scope=""', "unusable task cue words"),
        ):
            with self.subTest(attrs=attrs):
                adds, _, rejects = tags.parse_all(f"Done.\n<nsit add {attrs}>{RULE} | why: {WHY}</nsit>")
                self.assertEqual((adds, rejects[0]["reason"]), ([], reason))

    def test_a_task_with_a_folder_scope_keeps_its_scope(self):
        adds, _, _ = tags.parse_all(f'Done.\n<nsit add scope="books/**" task="export">{RULE} | why: {WHY}</nsit>')
        self.assertEqual((adds[0]["scope"], adds[0]["task"]), (["books/**"], ["export"]))

    def test_unusable_cue_words_refuse_the_tag(self):
        for task in ("", " , ", "export; rm -rf", "a" * 41, ",".join(f"w{i}" for i in range(9)), "<b>"):
            with self.subTest(task=task):
                adds, _, rejects = tags.parse_all(f'Done.\n<nsit add task="{task}">{RULE} | why: {WHY}</nsit>')
                self.assertEqual(adds, [])
                self.assertEqual(rejects[0]["reason"], "unusable task cue words")

    def test_a_cue_holding_a_secret_refuses_the_tag_and_keeps_nothing(self):
        # cue words are kept in tasks.md and state.json and printed into context, so they must not go unscrubbed
        fakes = ps.fake_secrets()
        for secret in (fakes["github"], fakes["aws"], fakes["aws"].lower(), fakes["openai"]):
            with self.subTest(secret=secret[:6]):
                self.assertIsNone(tags.cues(f"databricks api, {secret}"))
        self.prompt(CORRECTION)
        self.stop(f'Done.\n<nsit add task="export, {fakes["aws"].lower()}">{RULE} | why: {WHY}</nsit>')
        self.assertIn("unusable task cue words", self.log())
        self.assertEqual(ps.files_containing(self.tmp, [fakes["aws"], fakes["aws"].lower()]), [])

    def test_a_lower_case_only_key_written_in_upper_case_is_refused(self):
        # the stored lower case form is scrubbed too, or `DAPI…` becomes a kept `dapi…` token
        token = ("dapi" + "0123456789abcdef" * 2 + "-1").upper()
        self.assertIsNone(tags.cues(f"export, {token}"))
        self.prompt(CORRECTION)
        self.stop(f'Done.\n<nsit add task="export, {token}">{RULE} | why: {WHY}</nsit>')
        self.assertIn("unusable task cue words", self.log())
        self.assertEqual(ps.files_containing(self.tmp, [token, token.lower()]), [])

    def test_a_cue_word_over_twenty_characters_is_refused(self):
        self.assertIsNone(tags.cues("export, " + "a" * 21))
        self.assertIsNone(tags.cues("export, data " + "b" * 21))
        self.assertEqual(tags.cues("a" * 20 + " " + "b" * 19), ["a" * 20 + " " + "b" * 19])

    def test_cue_words_are_lower_case_without_repeats(self):
        self.assertEqual(tags.cues(" Export ,CSV, export,  data   dump "), ["export", "csv", "data dump"])


class CueMatch(Base):
    """A cue matches at the start of a word in the prompt, in the cue's own form or its stem: a cue written as
    "refunding" reaches "refund" and "refunds" (job 3 b: otherwise the cue misses the prompt it was kept for)."""

    def test_a_cue_written_with_an_ending_reaches_the_plain_word(self):
        for cue, prompt in (
            ("refunding", "computes a partial refund for returned items"),
            ("refunding", "Create books/billing/refunds.py"),
            ("invoicing", "send the invoice"),
            ("charges", "charge the card"),
            ("exported", "add an export"),
            ("payments", "one payment"),
            ("files", "a new file"),
            ("processes", "process the queue"),
            ("billing amounts", "check the bill amount"),
        ):
            with self.subTest(cue=cue):
                self.assertTrue(tags.cue_in(cue, prompt))

    def test_everything_the_cue_as_written_matched_still_matches(self):
        for cue, prompt in (
            ("export", "Exporting the invoices too."),
            ("csv", "add a CSV dump"),
            ("data dump", "write a data dump"),
            ("dry-run", "add a dry-run flag"),
            ("write_rows", "call write_rows here"),
            ("billing amounts", "the billing amounts are off"),
        ):
            with self.subTest(cue=cue):
                self.assertTrue(tags.cue_in(cue, prompt))

    def test_a_cue_still_starts_a_word(self):
        self.assertFalse(tags.cue_in("exporting", "Rename the reexport helper."))
        self.assertFalse(tags.cue_in("refunding", "a nonrefund case"))

    def test_a_short_word_is_not_cut_to_a_stem(self):
        """Only an ending that leaves four letters or more comes off, and never the `s` of `ss`."""
        for cue, prompt in (
            ("string", "make it strict"),
            ("class", "fix the clash"),
            ("news", "a new helper"),
            ("used", "the user list"),
            ("thing", "this test"),
        ):
            with self.subTest(cue=cue):
                self.assertFalse(tags.cue_in(cue, prompt))

    def test_the_cue_words_of_job_3_b_reach_its_task_and_miss_the_other(self):
        cues = ["charging", "refunding", "invoicing", "payments", "billing amounts"]
        task = "Create books/billing/refunds.py with a function that computes a partial refund for returned line items."
        other = (
            "In books/analytics/revenue.py, add a function that returns the average order value for a list of orders."
        )
        self.assertTrue(any(tags.cue_in(c, task) for c in cues))
        self.assertFalse(any(tags.cue_in(c, other) for c in cues))


class Hooks(Base):
    def keep_task(self, tag=TASK_TAG):
        self.prompt(CORRECTION)
        return self.stop("Done: switched it to write_rows.\n" + tag)

    def tasks_md(self):
        with open(os.path.join(self.project, store.TASKS_FILE), encoding="utf-8") as f:
            return f.read()

    def project_md(self):
        with open(os.path.join(self.project, store.RULES_DIR, store.PROJECT_FILE), encoding="utf-8") as f:
            return f.read()

    def test_a_task_rule_goes_to_its_own_file_with_its_cue_words(self):
        self.assertQuiet(self.keep_task())
        text = self.tasks_md()
        self.assertTrue(text.startswith(store.TASKS_HEADER))
        self.assertIn(f"- {RULE}\n", text)
        self.assertIn("  applies when: export, csv, json\n  <!-- nsit:r1 -->\n", text)
        with open(os.path.join(self.project, store.STATE_FILE), encoding="utf-8") as f:
            entry = json.load(f)["rules"]["r1"]
        self.assertEqual((entry["file"], entry["task"]), (store.TASKS_FILE, ["export", "csv", "json"]))
        # nothing under .claude/rules/ holds the rule: only project.md's pointer, naming the task and the file
        project = self.project_md()
        self.assertNotIn("write_rows", project)
        self.assertIn(f"* `{store.TASKS_FILE}`, rule r1: before work on export, csv, json\n", project)
        self.assertEqual(sorted(os.listdir(os.path.join(self.project, store.RULES_DIR))), [store.PROJECT_FILE])

    def test_haikus_empty_scope_task_tag_is_kept_as_a_task_rule(self):
        """The tag as Haiku wrote it in job 3 b, end to end: kept in tasks.md, never under .claude/rules/."""
        self.assertQuiet(self.keep_task(f'<nsit add task="export, csv, json" scope="" >{RULE} | why: {WHY}</nsit>'))
        self.assertIn("  applies when: export, csv, json\n  <!-- nsit:r1 -->\n", self.tasks_md())
        self.assertNotIn("write_rows", self.project_md())

    def test_a_task_in_one_folder_stays_in_that_folders_file(self):
        self.keep_task(f'<nsit add scope="books/billing/**" task="invoice">{RULE} | why: {WHY}</nsit>')
        self.assertFalse(os.path.exists(os.path.join(self.project, store.TASKS_FILE)))
        self.assertIn(RULE, self.read_rule_file("books-billing.md"))

    def read_rule_file(self, name):
        with open(os.path.join(self.project, store.RULES_DIR, name), encoding="utf-8") as f:
            return f.read()

    def test_a_prompt_with_a_cue_word_brings_the_rule_in(self):
        self.keep_task()
        for prompt in ("In books/analytics/cohorts.py, add a CSV dump of the cohorts.", "Exporting the invoices too."):
            with self.subTest(prompt=prompt):
                _, out, _ = self.prompt(prompt, prompt_id="p2")
                self.assertIn("never-say-it-twice: rule r1 applies to this work", out)
                self.assertIn(RULE, out)
                self.assertIn(f"(why: {WHY})", out)

    def test_a_prompt_without_a_cue_word_gets_nothing(self):
        self.keep_task()
        for prompt in ("Add a function that totals payments per customer.", "Add a refund for returned items."):
            with self.subTest(prompt=prompt):
                _, out, _ = self.prompt(prompt, prompt_id="p2")
                self.assertNotIn("applies to this work", out)

    def test_a_cue_must_start_a_word(self):
        self.keep_task()
        _, out, _ = self.prompt("Rename the reexport helper.", prompt_id="p2")
        self.assertNotIn("applies to this work", out)

    def test_a_cue_with_an_ending_brings_the_rule_in_for_the_plain_word(self):
        """Job 3 b: with the tag as Sonnet wrote it, the refund prompt got nothing, since "refunding" is not at the
        start of "refund"."""
        self.keep_task(f'<nsit add task="charging, refunding, invoicing">{RULE} | why: {WHY}</nsit>')
        _, out, _ = self.prompt("Compute a partial refund for returned line items.", prompt_id="p2")
        self.assertIn("never-say-it-twice: rule r1 applies to this work (refunding)", out)

    def test_task_rules_are_deduped_and_found_by_id(self):
        self.keep_task()
        self.keep_task()
        self.assertEqual(self.tasks_md().count(f"- {RULE}"), 1)
        self.assertIn("duplicate of r1", self.log())
        found = store.rule_for(self.project, "r1")
        assert found is not None
        self.assertEqual((found["file"], found["text"], found["why"]), (store.TASKS_FILE, RULE, WHY))

    def test_a_rule_deleted_from_tasks_md_comes_in_no_more(self):
        self.keep_task()
        path = os.path.join(self.project, store.TASKS_FILE)
        with open(path, "w", encoding="utf-8") as f:
            f.write(store.TASKS_HEADER)
        _, out, _ = self.prompt("Add a CSV export.", prompt_id="p2")
        self.assertNotIn("applies to this work", out)
        self.assertIsNone(store.rule_for(self.project, "r1"))
