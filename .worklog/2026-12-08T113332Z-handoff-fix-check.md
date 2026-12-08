**Their words:**

(none since the last entry)

**What I did:**

- The handoff landing reviewer found one bug, in the "Waiting to land" line I had written: it left out the widened tag unit under review in another session, and listed walk-budget as ready although it waits for the person. Its notes:
  1. The README's "The commits after `5b5008d` change only docs" is no longer true; code fixes landed since.
  2. "Known limits are in the README" read as if the three runs were the only losses.
  3. The handoff's Finishing summary leaves out the reminder fix.
- I fixed the line (the tag unit is waiting to land; walk-budget and shell-block wait on the person) and reworded the known-limits bullet for note 2. `./test` passed. I started the fix check; it is still running.
- Note 1 is a README fix for a later docs unit.

**Files changed:** none committed. Uncommitted: notes/handoff.md.

**Where it stands:** waiting for the handoff fix check, and for the person on shell-block and walk-budget.
