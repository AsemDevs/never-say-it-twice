**Their words:**

(none since the last entry)

**What I did:**

- The job 4 session pointed out a gap in the `between` step for job 2. The person approved a `restore` of `shop/orders.py` after session 1 in job 2's a to c. So when session 2 writes plain `/orders/` (every control, and any plugin run that misses), job 2's later `replace` op finds nothing. The run would go invalid instead of grading as a fail at session 2.
- I agreed to an optional `"may_match_nothing": true` on `replace`: it records an empty file list and carries on. Every other case still raises.
- A reviewer is running on the step, so I made no edit. The flag lands as a small follow-up unit after this one.

**Files changed:** none

**Where it stands:** waiting for the reviewer on the `between` step. The follow-up for `may_match_nothing` comes next.
