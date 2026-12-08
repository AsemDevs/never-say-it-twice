"""Nomination (§5, §11): the word list, the excerpt (§6) and the reminder line.

The phrasings here are made up for these tests; none is taken from an eval scenario.
"""

import unittest

import plugin_support as ps
from nsit import nominate

CORRECTIONS = [
    "No, we run migrations with alembic, not raw SQL.",
    "Please don't touch the vendored folder.",
    "Use pnpm rather than npm in this repo.",
    "You should use the logger here.",
    "Use the logger instead of print.",
    "From now on, write the tests with pytest.",
    "I prefer f-strings over format().",
    "Actually the config lives in settings.toml.",
    "Never commit straight to the release branch.",
    "We use tabs in the Makefile, always.",
    "Stop adding type: ignore comments.",
    "Keep the old endpoint until the mobile app ships, because older clients still call it.",
    "That's wrong, the cache key needs the tenant id.",
    "Make sure every handler logs its request id.",
    "Avoid global state in the workers.",
    "Wait, that isn't how we name branches here.",
    # widened 7 Dec (DECISIONS, Word list, "Widened"): the person's four phrasings, then one of each new kind
    "Leave that alone.",
    "Revert that.",
    "Only use the shared HTTP client.",
    "Stick to the existing naming.",
    "Put the old timeout back.",
    "Bring back the retry loop.",
    "You renamed the fixtures, why?",
    "the reports module is off limits",
    "we only deploy from tags",
    "ugh, semicolons again",
    "i didnt want a new file",
]

TASKS = [
    "Add a function that returns the order total.",
    "Rename the variable to total_price.",
    "What does this module do?",
    "Write a test for the parser and run it.",
    "Notes from the meeting are in docs/notes.md, summarise them.",
    "Create a CLI command that exports the report as CSV.",
    # near the widened words, but tasks
    "Revert commit 4f2a9c1 on the release branch.",
    "Restore the staging database from last night's backup.",
    "Leave a comment on each public function.",
    "Bring the dependencies up to date.",
    "",
]


class Hits(unittest.TestCase):
    def test_corrections_hit(self):
        for prompt in CORRECTIONS:
            with self.subTest(prompt=prompt):
                self.assertTrue(nominate.hits(prompt))

    def test_plain_tasks_miss(self):
        for prompt in TASKS:
            with self.subTest(prompt=prompt):
                self.assertFalse(nominate.hits(prompt))

    def test_none_misses(self):
        self.assertFalse(nominate.hits(None))


class Excerpt(unittest.TestCase):
    def test_starts_at_the_first_hit_sentence(self):
        prompt = "Thanks, that works. Actually, use the logger, because print output gets lost in CI."
        self.assertEqual(nominate.excerpt(prompt), "Actually, use the logger, because print output gets lost in CI.")

    def test_several_hits_start_at_the_first(self):
        prompt = "Looks good. No, use pnpm. We never use npm here because the lockfile differs."
        self.assertEqual(nominate.excerpt(prompt), "No, use pnpm. We never use npm here because the lockfile differs.")

    def test_non_hit_is_the_start_of_the_prompt(self):
        self.assertEqual(
            nominate.excerpt("Add a function that returns the order total."),
            "Add a function that returns the order total.",
        )

    def test_trimmed_at_a_word_boundary(self):
        prompt = "No, " + " ".join([f"word{i}" for i in range(200)])
        out = nominate.excerpt(prompt)
        self.assertLessEqual(len(out), nominate.EXCERPT_MAX)
        self.assertTrue(out.endswith("…"), out)
        self.assertRegex(out[:-1], r"word\d+$")

    def test_whitespace_is_collapsed(self):
        self.assertEqual(nominate.excerpt("No,\n\n  use   pnpm.\n"), "No, use pnpm.")

    def test_secrets_are_scrubbed(self):
        secret = ps.fake_secrets()["github"]
        out = nominate.excerpt("No, the token is " + secret + " so use the env var instead.")
        self.assertNotIn(secret, out)
        self.assertIn("use the env var instead", out)

    def test_empty(self):
        self.assertEqual(nominate.excerpt(""), "")
        self.assertEqual(nominate.excerpt(None), "")


class Reminder(unittest.TestCase):
    def test_reminder_teaches_the_tag(self):
        r = nominate.REMINDER
        self.assertIn("<nsit add scope=", r)
        self.assertIn("| why:", r)
        self.assertIn("</nsit>", r)
        # lean to keeping when unsure (the person's call, 7 Dec), but a plain request gets no tag
        self.assertIn("unsure whether that's lasting, keep it", r)
        self.assertIn("A plain request with no correction or preference gets no tag.", r)
        self.assertNotIn("\n", r)  # one line (§5)

    def test_a_kind_of_work_in_any_folder_takes_a_task_cue_not_star(self):
        """Job 3 d (7 Dec): "whenever you write an export … in any folder" was tagged scope="*" with no cue, so the
        rule's text went into project.md, which loads in every session (the person's call: "yes task wording")."""
        r = nominate.REMINDER
        self.assertIn("or * if it applies to every change.", r)
        self.assertIn("even when that work can happen in any folder: * is only for a rule about every change.", r)
        self.assertNotIn("applies everywhere", r)

    def test_reminder_names_nothing_project_specific(self):
        for word in ("dispatch", "gateway", "get_json", "shop", "rate", "platform", "nightly"):
            self.assertNotIn(word, nominate.REMINDER)

    def test_reminder_asks_for_a_guard_only_when_the_words_forbid_files_or_a_command(self):
        # Haiku's job 1 b (7 Dec): a guard asked for on a how-to rule blocked correct work in the next session.
        forbidding = "No, please take that back out and don't change anything in shop/platform/."
        r = nominate.reminder(forbidding)
        self.assertEqual(r, nominate.REMINDER + " " + nominate.GUARD_ASK)
        self.assertIn('guard="Bash(', r)
        self.assertIn('guard="Edit(', r)
        self.assertIn("when unsure, leave guard out", r)
        self.assertNotIn("\n", r)
        for how_to in (
            "No, not get_json. API calls here go through gateway.dispatch, because the http helpers skip the gateway.",
            "That should use dispatch from shop/gateway.py rather than get_json.",
        ):
            with self.subTest(prompt=how_to):
                self.assertEqual(nominate.reminder(how_to), nominate.REMINDER)
        self.assertNotIn("guard", nominate.REMINDER)


class Forbids(unittest.TestCase):
    """The person's words forbid changing files or running a command (§12, the person's call, 7 Dec)."""

    def test_forbidding_words(self):
        for prompt in (
            # job 6's three corrections
            "No, please take that back out and don't change anything in shop/platform/. Another team overwrites it.",
            "Please undo that: we never edit anything under shop/platform/ ourselves.",
            "Hmm, revert that and leave shop/platform/ alone. The platform team re-syncs it nightly.",
            "Do not run npm test here, it takes ten minutes.",
            "Never deploy from a laptop.",
            "Don’t touch the migrations folder.",
            "vendor/ is off limits.",
            "Stay out of generated/, it's rebuilt on every build.",
            "No edits to the lockfile by hand.",
            "You shouldn't ever push to main directly.",
        ):
            with self.subTest(prompt=prompt):
                self.assertTrue(nominate.forbids(prompt))

    def test_write_create_and_add_forbid_too(self):
        """The person's call (8 Dec): writing, creating or adding files is changing them, in the active and the
        passive, so these rules get their guard. Only when files, a folder, a path or "by hand" follows within a
        few words (narrowed, 8 Dec): those verbs alone are how-tos ("stop adding comments")."""
        for prompt in (
            "never write files under prisma/migrations by hand",
            "do not write migration files by hand",
            "files under prisma/migrations are never written by hand",
            "don't create files in src/generated/, the build makes them",
            "config/ files are never created by hand",
            "don't add anything to vendor/",
            "locales are never added to by hand, only synced",
            "we never rewrite CHANGELOG.md",
            "don't create a new folder for this",
        ):
            with self.subTest(prompt=prompt):
                self.assertTrue(nominate.forbids(prompt))

    def test_write_create_and_add_alone_forbid_nothing(self):
        """How-tos with those verbs and nothing about files after them (narrowed, 8 Dec)."""
        for prompt in (
            "stop adding print statements everywhere",
            "don't write such deep nesting, return early",
            "never create a class just to hold one function",
            "don't add new libraries without asking me",
            "Stop writing long docstrings. One line is enough.",
        ):
            with self.subTest(prompt=prompt):
                self.assertFalse(nominate.forbids(prompt))

    def test_how_to_words_forbid_nothing(self):
        for prompt in (
            # job 1's corrections, a to c, and its recall and new-file corrections
            (
                "No, not get_json. API calls here go through gateway.dispatch, because the http helpers hit the "
                "backend directly and skip the gateway's rate limiting. Switch that function over please."
            ),
            (
                "That should use dispatch from shop/gateway.py rather than get_json. The old http helpers go around "
                "the gateway, so they dodge its rate limits. Can you change it?"
            ),
            "Hmm, not get_json: the http helpers talk to the backend directly and bypass the gateway's rate limiter.",
            "One thing about packages/cli's commands: no console.log or console.error in them.",
            "No, not the root npm test for cli changes. For anything in packages/cli, run npm run quick-check instead.",
            "Always use retryFetch instead of fetch.",
            # tool swaps and plain statements (review, 7 Dec): a bare `not` or `can't` forbids nothing
            "Use pnpm install, not npm install, in this repo.",
            "Build with `yarn build`, not `npm run build`.",
            "don't use npm install here, use pnpm install",
            "I can't run the tests here, the docker daemon is down.",
            "That's not running through shop/gateway.py. API calls here go through dispatch, not get_json.",
            "Changes not staged for commit: modified: shop/orders.py",
            "",
            None,
        ):
            with self.subTest(prompt=prompt):
                self.assertFalse(nominate.forbids(prompt))


if __name__ == "__main__":
    unittest.main()
