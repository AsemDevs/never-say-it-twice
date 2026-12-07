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
        self.assertIn("one-off", r)
        self.assertNotIn("\n", r)  # one line (§5)

    def test_reminder_names_nothing_project_specific(self):
        for word in ("dispatch", "gateway", "get_json", "shop", "rate", "platform", "nightly"):
            self.assertNotIn(word, nominate.REMINDER)

    def test_reminder_asks_for_a_guard_only_for_a_forbidden_command_or_files(self):
        r = nominate.REMINDER
        self.assertIn("forbids running a command or changing certain files", r)
        self.assertIn('guard="Bash(', r)
        self.assertIn('guard="Edit(', r)


if __name__ == "__main__":
    unittest.main()
