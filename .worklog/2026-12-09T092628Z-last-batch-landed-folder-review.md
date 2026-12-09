**Their words:** (none since the last entry)

**What I did:** The light review of results r3 and env every value passed. The staged diff equalled the two patches; `./test` passed; `./check` had no FAIL; the guardrails held; line 9 and `## Results` were kept. Audit confirmed its read of the env fix directly: clean, two notes. I committed the batch as 6ec3fab (pre-commit `./test` passed), pushed, and watched CI: `ci` and `check` both passed. I sent the sha to audit and cleanup. Job 4 sent the lesson-folder fix, which lands on its own as the person ordered. When a cd is skipped, the lesson names the folder, and make's missing target, a missing python module and zsh's command not found count as failures under tail. Its sha256 matches. It applied cleanly on 6ec3fab with --3way and no conflicts, and is staged with one light `reviewer` running. Audit's review of it is its gate, so I commit only once audit says it's clean.

**Files changed:** README.md, evals/README.md, DECISIONS.md, docs/how-it-works.md, solution/hooks/nsit/scrub.py, tests/test_plugin_scrub.py and .worklog entries (in 6ec3fab). Staged: the lesson-folder fix (lessons.py, main.py, store.py, two new test files, docs/how-it-works.md, DECISIONS.md).

**Where it stands:** not finished: waiting for the light review and audit's read of the folder fix.
