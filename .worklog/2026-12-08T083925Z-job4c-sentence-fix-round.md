**Their words:**

(none since the last entry)

**What I did:**

- The reviewer on my two README cause fixes found one bug: job 4 c run 3 didn't have "only" one test run that sourced `.env`. Session 1 saw `make test` fail twice before the refused sourced call; the grader's "fail" verdict agrees. The example list checked out.
- Fix round 1:
  - rewrote the sentence to say session 1 saw `make test` fail twice and the working call was refused;
  - took two notes: session 2's refusals named exactly (its Edit and its test run), and the invalid example's qualifier limited to the Sonnet runs, since a Haiku run was invalid with no denial.
- The reviewer's third note: the run transcript holds the scenario's fake secret. I quoted nothing from it.
- `./test` passed and `./check` has no FAIL. I started a fix check; it is still running.

**Files changed:** uncommitted: `README.md`.

**Where it stands:** waiting for the fix check; the scrubber and replace-form units are queued behind it.
