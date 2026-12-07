**Their words:**

(none since the last entry)

**What I did:**

- The reviewer on the word-list unit reported nothing open, with two notes:
  - job 6 c's newly nominated plain task needs the promised Haiku backstop run;
  - "have to" is a common phrase, so the backstop will ask more often.
- I committed the word list as `05e1b6a` (`./test` and the git hooks exit 0) and pushed. CI's `ci` (47870925202) and `check` (47870925807) both succeeded.
- The job 4 session handed over job 2's modules as a patch. I told it I'd land it after "keep less".
- I built "keep less": the prompt note no longer keeps the prompt. It keeps short SHA-256 digests of the prompt's runs of one to four words and of its backticked spans, and Stop hashes each command to check whether the person named it. I recorded this as call 13 in DECISIONS §12, with the how as *mine*.
- An existing test caught a crash on a lone surrogate in a prompt. I fixed it by encoding with replacement.
- `./test` passed (exit 0). I started one reviewer on this unit. It is still running; I have no result yet.

**Files changed:** `solution/hooks/nsit/lessons.py`, `solution/hooks/nsit/main.py`, `tests/test_plugin_lessons.py`, `DECISIONS.md`

**Where it stands:** "keep less" is waiting for its reviewer. Then job 2's patch lands as its own unit, then the job 3 runs.
