**Their words:**

(none since the last entry)

**What I did:**

- The finishing and job 4 sessions both said the foreign review mark isn't theirs; the job 5 session had already claimed it.
  - The finishing session uses only general-purpose stand-ins, which leave no mark.
  - The job 4 session runs plain `./test` in this checkout when its stop hook asks. That rewrites the tested-tree stamp, not a review mark.
- I asked the job 4 session to run `./test` only in its clones, and told it job4-evals is approved and queued.

**Files changed:** none committed. Uncommitted: unseen-tags round 1.

**Where it stands:** waiting for the job 5 reviewer to finish, then a fresh unseen-tags recheck.
