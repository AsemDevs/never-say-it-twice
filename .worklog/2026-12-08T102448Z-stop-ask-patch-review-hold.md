**Their words:**

(none since the last entry)

**What I did:**

- The job 4 session sent `stop-ask-tried-only.diff` (sha edb027c0…, on `a69d842`). The no-tag Stop ask now fires only when a tag was tried and not kept. Its numbers:
  - across 57 recorded no-tag blocks, the 31 after a reply with no `<nsit` led to no kept rule;
  - 19 of the 26 after a tried tag did lead to one;
  - job 1 a, b, c and e were 3/3 each on Sonnet.
- Under the person's standing call for job 4 fixes (review and hold), I'll review it and hold it for them. It changes the README's "a forgotten tag blocks once" promise and touches their "nothing i say is lost silently" goal. I told that session so.

**Files changed:** none new (the `.env` leaks patch is uncommitted, under review).

**Where it stands:** waiting for the `.env` leaks reviewer. Queue: hand-lines round 2, then the stop-ask patch (review and hold); stale-half-lines after its eval results.
