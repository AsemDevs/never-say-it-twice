**Their words:**

yes one fix round on the three bugs, tests first, then expiry a 6 times and b and c 3 times again and hand it back to slice 3. if its review finds more, stop, we ship without the anchor ask

**What I did:**

- **The base:** in a fresh scratch clone at main 58e72d8, I applied the end-ask patch; it applied cleanly.
- **Tests first:** four new tests in the end-ask test file (a guarded rule of this turn takes its end and keeps its guard; an open proposal doesn't block twice; a dropped anchor gets the ask with its reason; the ask keeps the rule's form). All four failed first.
- **The fixes, in main.py and nominate.py:**
  - The note keeps this turn's kept ids, so a replace of one counts as named, and the old guard and check are re-applied after the replace.
  - Only a newly raised proposal blocks after a block.
  - The no-end check reads what was kept, and the ask says why an anchor was left off.
  - The ask asks for the same scope/task/moment as before.
- **Checks:** ./test passes in the clone except the hooks-path check.
- **The patch:** end-ask-r2.patch (sha256 b4f6d89c…), written before the runs.
- **The runs (Sonnet, from that tree):** expiry a 5/6, b 3/3, c 3/3. a's failure is the old scope miss (the rule kept for shop/orders.py only); the rule had its anchor and retired.
- **The hand-back:** I wrote END-ASK-r2.md and handed the patch back to slice 3, saying that more findings mean it doesn't ship.

**Files changed:** none in this checkout except this entry. The patch and notes are in the trials folder; the code is in my scratch clone.

**Where it stands:** handed back to slice 3 for its review. If it finds more, I stop and the anchor ask doesn't ship.
