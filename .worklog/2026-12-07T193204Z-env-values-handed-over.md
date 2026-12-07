**Their words:**

(none since the last entry)

**What I did:**

- The "finishing: scrubber cases" session handed over the `.env` values patch, rebuilt on `75f1a19`. It touches `scrub.py`, `main.py`, two test files, DECISIONS §15, the README's Secrets sentence and the spec. They say `./test` passed on a fresh clone. Their stand-in review found one bypass, since fixed, and the fix check found nothing open. Their latest test pins and one rebuilt line haven't been reviewed. Two calls are open with the person: whether word-like values (`DB_PASSWORD=password`) should stay in rule wording, and whether names that only start with a secret word (`TOKEN_ALGORITHM=HS256`) should count. Today both drop.
- The person's new order puts the `.env` values after the brief check and job 5. So I told that session I'd ask the person whether to land it now or after job 5.
- No edits; the scope-move reviewer is still running.

**Files changed:** none

**Where it stands:** waiting for the scope-move reviewer, and for the person on the brief-check reading and the `.env` patch's timing.
