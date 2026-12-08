**Their words:**

(none since the last entry)

**What I did:**

- The README reviewer found two bugs in my results text:
  1. Wrong Haiku counts: I had taken 11/10/4 from the job 4 session's message, and the table gives 13/7/5. I recounted the table and got 13/7/5 too.
  2. An unbacked claim that every variant's control run failed: no failing control is recorded for about ten variants.
- Its notes:
  1. The invalid definition was narrower than evals/README.md.
  2. Job 4 c's permission-list sentence had no cited source, and its third run's cause was missing a step.
  3. Scope c and d had no pass mark.
- Fix round 1:
  - corrected the Haiku counts;
  - replaced the control claim with a pointer to evals/README.md;
  - widened the invalid definition with examples and a pointer;
  - completed job 4 c's cause and cited the person's call in DECISIONS;
  - said scope c and d have no pass mark and are the person's to decide.
- `./test` passed and `./check` has no FAIL. I started a fix check; it is still running.

**Files changed:** uncommitted: `README.md`.

**Where it stands:** waiting for the fix check.
