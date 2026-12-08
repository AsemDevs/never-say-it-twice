**Their words:**

(none since the last entry)

**What I did:**

- The job 5 session sent `stale-half-lines.patch` (sha 86f3b51e…, from `85bc9ae`). It asked me to hold it until its eval runs for job 2 stale d and expiry e, which need its person's yes. The patch:
  - stops proposing removal of a whole `CLAUDE.md` line when only part of it is stale;
  - finds a moved file among same-named files;
  - names "master" rather than "main" in the merged reason.
- I'm holding it unapplied and told that session so.

**Files changed:** none new (the `.env` leaks patch is uncommitted, under review).

**Where it stands:** waiting for the `.env` leaks reviewer; then hand-lines round 2; stale-half-lines after its eval results.
