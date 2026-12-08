**Their words:**

yes run stale d and expiry e

**What I did:**

- **The runs:** job2-stale-claude-md d and job2-expiry e, three each on Sonnet, from my scratch clone with stale-half-lines.patch applied. I graded each run.
- **Stale d:** 3 of 3 pass.
- **Expiry e:** 2 of 3 pass.
  - In all three runs the rule ended by itself, and its reason still says "merged into main" on this main repo.
  - Run 2 failed in session 2 only: the rule was kept for shop/orders.py alone, so the new shop/exchanges.py didn't get it. That is the one-file-scope known limit the person kept earlier today, not this patch.
- **The hand-over:** I sent the results to slice 3 so it can review and land the patch.

**Files changed:** none except this entry.

**Where it stands:** handed to slice 3 for review and landing.
