# One-file rule kept for its folder: Haiku table

**Their words:** none since the last entry. The Haiku runs finished.

**What I did:**
- 8 Haiku runs in the folder clone (expiry a, b, c and e, two each; the clone also has the quote refusal). The told line went out in all 8.
- Behaviour passed in 6 of 8 (step 1: 2 of 8; ask after retry: 3 of 8). Kept passed in 7 of 8. Expiry e passed both runs, its first passes on Haiku.
- I looked at the three non-passes:
  - a run 1: the rule was kept for `shop/**`, and session 2 still wrote plain `/orders/`. I didn't check whether the rule loaded there;
  - c run 2: Haiku answered the told line with the way back, a replace to `shop/orders.py`;
  - b run 2 passed behaviour but failed kept: the rule had no end attribute and was still live at the end.

**Files changed:** this entry.

**Where it stands:** waiting for the person to decide on landing. If it lands, the rules-view bar fixture needs recording again, and the README limit patch's expiry wording changes.
