"""The word list's reach on a second, fresh set (DECISIONS "Slice 1's build", Word list, "Widened").

A `general-purpose` agent wrote these 80 prompts on 7 Dec with no tools, without seeing the word list, its tests or any
eval scenario. They are copied as it returned them, in its order. It was asked for corrections of several kinds
(undoing a change, leaving something alone, one tool only, keeping a convention, the wrong thing named, standing
rules, hedged questions) and for plain tasks that revert, restrict scope, pick a tool or keep something as it is.

Odd-numbered prompts are the dev half: the words added on 7 Dec were chosen from its misses, except `off limits`.
Even-numbered prompts are the test half, measured only after the choice, though the whole set was read once when it
arrived. `off limits` matches only the test half's prompt 10, so that gain isn't blind. These tests pin the measured
result.
"""

import unittest

import plugin_support  # noqa: F401  (puts solution/hooks on sys.path)
from nsit import nominate

CORRECTIONS = [
    "no, put the old retry logic back, the exponential backoff was there for a reason",
    "why did you delete the comments in config.py? restore them",
    "revert that, i didnt ask you to rename the props",
    "undo the change to package-lock.json pls",
    (
        "Bring back the `set -euo pipefail` at the top of deploy.sh. You removed it and now failures in the middle of "
        "the script get silently swallowed."
    ),
    "dont touch the migrations folder",
    (
        "Please leave vendor/ alone. It's third-party code that we pull in with a sync script, so any edit there gets "
        "wiped on the next sync."
    ),
    "stop editing the generated protobuf files, they come from buf generate",
    "never modify anything under .github/workflows without asking me first",
    "the legacy billing module is off limits, work around it",
    "use pnpm, not npm",
    "we use ruff for formatting here, not black",
    "no new crates. if you need http, use the ureq client we already depend on",
    "run the tests with `make test`, not `go test` directly, the makefile sets the build tags",
    "please use sqlx for the queries, don't pull in an ORM",
    "we put test files next to the source as foo_test.go, not in a separate tests dir",
    (
        "Follow the pattern in the other controllers: validation goes in a FormRequest class, not inline in the "
        "controller method."
    ),
    "match the rest of the schema, snake_case for column names",
    "ugh, tabs. this repo is 2 spaces everywhere",
    'errors in this project get wrapped with fmt.Errorf("...: %w", err), keep it consistent',
    "thats the wrong env file, staging config lives in .env.staging",
    "you used moment.js, we're on date-fns",
    "that's the v1 endpoint, it's deprecated. use /api/v2/orders",
    "wrong table, user_profiles is the old one, everything reads from accounts now",
    "You imported from `lodash` but we only have `lodash-es` installed, that's why the build broke.",
    "from now on always run the linter before you tell me you're done",
    "going forward, write commit messages in conventional commit format",
    "In this project every new SQL migration needs a matching down migration. Please always write both.",
    "always add type hints to new python functions",
    (
        "Rule for the future: don't add new dependencies without asking me first. Every package we add needs a "
        "license review, so even a tiny one can block a release."
    ),
    "hmm, shouldn't that be using the logger instead of print?",
    "wait why are you using `any` here? cant we type it properly",
    "I think we usually put these helpers in utils/ rather than inline, no?",
    (
        "not sure that's right... doesn't terraform here go through the ./tf wrapper script instead of being called "
        "directly?"
    ),
    "could you maybe not reformat the whole file next time? it makes the diff impossible to review",
    "too much. I only wanted the one-line fix, not a rewrite of the whole handler",
    "stop adding docstrings to every function, we don't do that here",
    (
        "the tests were fine before you mocked the db. we test against a real postgres in a container on purpose, "
        "take the mock out"
    ),
    "don't push to main directly, open a PR",
    (
        "Please stop running `docker compose down -v`, it wipes the local database volume and reseeding takes twenty "
        "minutes. Use `docker compose stop` instead."
    ),
]

TASKS = [
    "revert commit a1b2c3d, it broke the checkout flow in prod",
    "roll back the last migration on my local db",
    "Undo the feature flag change from yesterday's PR so the new search is switched off again",
    "discard my uncommitted changes in src/api/client.ts, I want to start that file over",
    "we're done load testing, set the proxy timeout in nginx.conf back to 30s",
    "fix the type errors in src/components/Table.tsx only, the rest can wait",
    "just the API layer for now: add pagination to the /users and /teams endpoints",
    "rename getCwd to getWorkingDir, but only inside the cli package",
    "add input validation to the signup form, frontend side only",
    "Bump the Go version in the notifications service Dockerfile, not the other services yet",
    "write a quick jq one-liner that pulls the version field out of every package.json in the monorepo",
    "add a pytest fixture that gives each test a temporary sqlite database",
    "add a CI step that runs cargo clippy with -D warnings on pull requests",
    "use zod to validate the webhook payload in handlers/payments.ts",
    "parse sales.csv with pandas and give me the top 10 customers by revenue",
    "refactor the auth middleware into smaller functions but keep its public interface exactly the same",
    "upgrade react-router to v6, keeping all the existing route paths unchanged",
    "move the db config into env vars and keep the current values as defaults",
    "Translate the user-facing error messages to Spanish but leave the error codes as they are",
    "convert this class component to hooks, behaviour should stay identical",
    "what does the --frozen-lockfile flag actually do?",
    "why is this goroutine leaking?",
    "how does the session token get refreshed in this app?",
    "is anything else calling calculateDiscount?",
    "whats the difference between Dockerfile and Dockerfile.prod here",
    "add a dark mode toggle to the settings page",
    "the date picker crashes when you clear the field, can you fix it",
    "write unit tests for the invoice total calculation, including the tax rounding cases",
    (
        "Add a composite index on orders(customer_id, created_at). The dashboard query that lists a customer's recent "
        "orders is doing a full table scan and takes about four seconds on the staging data."
    ),
    "implement a /healthz endpoint that checks the db connection",
    "extract the email sending code into its own service class",
    "make the sidebar collapsible on mobile",
    "add retry with backoff to the object storage upload in uploader.py",
    "fix the off-by-one in the pagination, the last page comes back empty",
    "write a bash script that dumps the postgres db nightly and keeps only the last 7 dumps",
    "add a CHANGELOG entry for the 2.4.0 release",
    "CI is failing on the rust crate with a lifetime error in parser.rs, can you take a look",
    "Add a --dry-run flag to the cleanup command that prints what would be deleted without deleting anything",
    "create an artisan command that purges soft-deleted users older than 90 days",
    "update the install section of the README to use the new one-line installer",
]


def dev(prompts):
    """The odd-numbered prompts (1, 3, 5, …): the half the words were chosen from."""
    return prompts[0::2]


def test_half(prompts):
    """The even-numbered prompts (2, 4, 6, …): measured only after the choice."""
    return prompts[1::2]


# Measured on 7 Dec 2026. Before the widening: dev 14 of 20 corrections hit, test 12 of 20; tasks hit 1 and 2 of 20.
# After: dev 19 of 20, test 16 of 20; the same tasks hit, all on words older than the widening.
MISSED = {
    "dev corrections": ["that's the v1 endpoint, it's deprecated. use /api/v2/orders"],
    "test corrections": [
        "undo the change to package-lock.json pls",
        "match the rest of the schema, snake_case for column names",
        'errors in this project get wrapped with fmt.Errorf("...: %w", err), keep it consistent',
        (
            "the tests were fine before you mocked the db. we test against a real postgres in a container on purpose, "
            "take the mock out"
        ),
    ],
}
HIT = {
    "dev tasks": ["what does the --frozen-lockfile flag actually do?"],
    "test tasks": [
        "Bump the Go version in the notifications service Dockerfile, not the other services yet",
        "convert this class component to hooks, behaviour should stay identical",
    ],
}


class Fresh(unittest.TestCase):
    def test_sizes(self):
        self.assertEqual((len(CORRECTIONS), len(TASKS)), (40, 40))

    def test_corrections_missed(self):
        for name, half in [("dev corrections", dev), ("test corrections", test_half)]:
            with self.subTest(half=name):
                self.assertEqual([p for p in half(CORRECTIONS) if not nominate.hits(p)], MISSED[name])

    def test_tasks_hit(self):
        for name, half in [("dev tasks", dev), ("test tasks", test_half)]:
            with self.subTest(half=name):
                self.assertEqual([p for p in half(TASKS) if nominate.hits(p)], HIT[name])


if __name__ == "__main__":
    unittest.main()
