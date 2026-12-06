"""The word list's reach on a held-out set (DECISIONS "Slice 1's build", Word list).

The `researcher` agent wrote these 30 prompts blind, without seeing the word list, its tests or any eval scenario.
They are copied as it returned them. The word list was frozen before they were written and is never changed to make
one of them hit. These tests pin the measured result, so any change to the list shows up here.
"""

import unittest

import plugin_support  # noqa: F401  (puts solution/hooks on sys.path)
from nsit import nominate

CORRECTIONS = [
    "Please use pnpm instead of npm in this repo, the lockfile is pnpm-lock.yaml.",
    "hmm, no, don't mock the database in those tests, we run them against a real Postgres in docker compose.",
    "ok so from now on put new React components in src/components/ui and name the files in kebab-case.",
    "can we not use print() for debugging? We have a logger configured in app/log.py, use that.",
    "stop adding type: ignore comments, fix the types properly or ask me first.",
    "wrong test runner again, this project uses pytest -q with xdist, not unittest.",
    "Our commit messages are conventional commits, lowercase, no trailing period, e.g. fix(api): handle empty body.",
    "Use errors.Is and wrap with %w in Go code here, never compare error strings.",
    "dont use unwrap() in the library crate, return Result and let the caller decide, thats our rule",
    "Whenever you write SQL for us, use uppercase keywords and explicit JOIN syntax, never comma joins.",
    "no need to explain every change at the end, just give me a two line summary next time.",
    "In shell scripts always start with set -euo pipefail and quote your variables, I keep having to remind you.",
    "I'd rather you pin GitHub Actions to a commit SHA than a tag, security asked for that across all our workflows.",
    "that's the old config path, settings now live in config/app.toml and .env files are not used anymore.",
    "Please stop reformatting files you didn't touch; only run prettier on the changed ones.",
]

TASKS = [
    "Add a --dry-run flag to the cleanup CLI command that prints which files would be deleted without removing them.",
    "Why does this useEffect run twice on mount in development?",
    "Write a unit test for the parseDuration function covering empty strings, negative values and overflow.",
    "Rename the User model's `nickname` field to `display_name` and update the migrations, serializers and tests.",
    "Fix the off-by-one error in the pagination helper, page 2 repeats the last item of page 1.",
    "Summarise what the notes parser in this module does and list its public functions.",
    "Add a stopwatch component that starts, pauses and resets, and shows elapsed time in mm:ss.",
    "Refactor the retry logic in the HTTP client into a small reusable function with exponential backoff and jitter.",
    "Write a SQL query that returns the top five customers by total order value in the last 30 days.",
    "Can you explain how the knowledge base indexer decides which documents to re-embed, and where that logic lives?",
    "Add a GitHub Actions job that runs the linter and unit tests on every pull request against Node 20 and 22.",
    (
        "There is nothing printed when the server starts with an invalid port, so please make it exit with a clear "
        "error message and a nonzero status."
    ),
    (
        "Generate a README section describing how to set up the dev environment, run the migrations and start the "
        "worker, based on the Makefile."
    ),
    (
        "Convert this callback-based file reader in Node into async/await using fs/promises, keeping the same error "
        "behaviour."
    ),
    "Now that the schema has changed, update the seed script so it creates one admin user and ten sample projects.",
]

# Measured on 6 Dec 2026 with the frozen list: 14 of 15 corrections hit, 0 of 15 tasks hit.
CORRECTIONS_MISSED = [
    "I'd rather you pin GitHub Actions to a commit SHA than a tag, security asked for that across all our workflows.",
]
TASKS_HIT = []


class HeldOut(unittest.TestCase):
    def test_sizes(self):
        self.assertEqual((len(CORRECTIONS), len(TASKS)), (15, 15))

    def test_corrections_missed(self):
        self.assertEqual([p for p in CORRECTIONS if not nominate.hits(p)], CORRECTIONS_MISSED)

    def test_tasks_hit(self):
        self.assertEqual([p for p in TASKS if nominate.hits(p)], TASKS_HIT)


if __name__ == "__main__":
    unittest.main()
