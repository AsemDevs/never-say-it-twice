# Order corrected: python check before spec boxes, README when reached

**Their words:** "correction: python check lands right after the single file ask, before any spec box. the readme lands when you reach it and patches that touch it rebase"

**What I did:**
- I updated the queue: guard case (in review), scope b, the reminder r2 when back, the single-file ask, the python check, then spec boxes one per patch. I read "lands when you reach it" as: the README pass takes the first free slot instead of waiting for the end, and any later patch touching README.md or DECISIONS.md rebases onto it. So it goes right after scope b, or after the reminder if r2 is already back by then.

**Files changed:** this entry.

**Where it stands:** waiting for the guard-case review.
