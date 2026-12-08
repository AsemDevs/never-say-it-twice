# Reminder unit stays; scope c recorded

**Their words:** "leave it. the reminder unit stays as landed, no rollback and no change. every scored variant passes with it and the no tag fail shows only in scope c across the full set. record scope c as 7 of 12 against 11 of 12 before, as pointing at the unit, not proven"

**What I did:**
- **Wrote a docs-only DECISIONS patch** in a fresh clone of main at 52fa66c. It adds a known-limit bullet under the reminder unit's "On every message" entry:
  - scope c passes 7 of 12 with the unit, against 11 of 12 before it;
  - all 5 fails with the unit wrote no tag;
  - the p-values;
  - that it points at the unit but isn't proven;
  - the person's call that the unit stays.
- **Sent it to slice 3** to land (sha256 a0a9af87…b876).
- **Sent job 5 the person's wording** for the README's scope c line.

**Files changed:** this entry. Outside the repo: the docs clone and the patch file.

**Where it stands:** the DECISIONS patch is with slice 3 and the README wording with job 5. Nothing else is open on my side.
