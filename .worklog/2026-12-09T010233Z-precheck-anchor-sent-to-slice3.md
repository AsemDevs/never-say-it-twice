**Their words:** none since the last entry.

**What I did:**
- The last fix check, a general-purpose agent, found nothing open. It confirmed four things:
  - the duplicate bullet is gone;
  - the two DECISIONS sentences are true;
  - the approved reviewer.md clause is in word for word;
  - the stacked anchor diff equals the one checked in its own clone.
- I copied both patches to the shared trials folder (own-parts/):
  - `edit-guard-precheck-r3-on-0d4d958.patch`, sha256 bc589f6c…f811;
  - `anchor-ignored-folders-r2-on-precheck-r3.patch`, sha256 dd16892b…72cb.
- I checked that they apply in order with `git apply` on 0d4d958, which is still main's tip.
- I sent both to slice 3 with the person's approvals, the review record and the proof, and asked for the pushed sha and the CI result.
- Escapes this session: none new.

**Files changed:** this entry, plus the two patch files in the shared trials folder.

**Where it stands:** done on my side. Both are with slice 3 for landing.
