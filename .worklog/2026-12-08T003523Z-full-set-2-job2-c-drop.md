# Full set: job 2 expiry c dropped from 3 of 3 to 2 of 3

**Their words:** none since the last entry.

**What I did:**
- **Job 2's expiry scenario, variant c, came in at 2 of 3.** It passes the 2-of-3 bar, but it was 3 of 3 in the first set, and the reminder fix's goal says no 3-of-3 variant drops. So I told the person at once.
- **Looked at the failed run (r1):**
  - Session 1 kept the rule with its anchor, but scoped to `shop/orders.py` only.
  - Session 2's task was to create `shop/notes.py`. It read the rule file and `orders.py`, then wrote the new function with `/orders/` instead of `/legacy/orders/`.
  - Session 3 was right.
  - This is the same cause as job 2's variant a failure in the first set: a rule scoped to one file, with the next session working in another.
- The run goes on.

**Files changed:** this entry.

**Where it stands:** the full set is running. The person was told about the drop.
