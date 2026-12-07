**Their words:**

> yes empty scope. yes env too.

**What I did:**

- I built "empty scope": a tag with `task=` or `moment=` and an empty or blank `scope=""` is now read as no scope (`*`), instead of being refused. An empty scope on its own, or with unusable cue words, is still refused.
- Tests:
  - parse tests for both cases;
  - an end-to-end test with the tag as Haiku wrote it in job 3 b. It is kept in tasks.md, and nothing goes under `.claude/rules/`.
- I recorded the person's call in DECISIONS (Job 3's evals).
- `./test` passed (exit 0). I started one reviewer. It is still running; I have no result yet.
- "Env too" (the guard also refusing `env NAME=value …` and `export NAME=value`) comes as its own unit after this one is committed, since no edits happen while a reviewer runs.

**Files changed:** `solution/hooks/nsit/tags.py`, `tests/test_plugin_tasks.py`, `DECISIONS.md`

**Where it stands:** waiting for the reviewer. Then come "env too", then the job 3 docs unit.
