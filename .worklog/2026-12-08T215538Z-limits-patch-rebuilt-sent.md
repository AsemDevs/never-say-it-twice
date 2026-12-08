**Their words:** none since the last entry (messages came from slice 3: batch 1 with eval results and the extensions table pushed as `a776962`, CI `ci` and `check` green; the person said "land readme limits" in its session).

**What I did:**
- Rebuilt the README limits patch on `a776962` in a new scratch clone. The 3-way apply conflicted only on placement next to the rewritten scrubber bullet. I kept main's new scrubber bullet as it is and put my two bullets above it. The resolved diff makes the same changes the review passed.
- Checked that `guards.py` and `store.py` didn't change between `589dfce` and `a776962`, and that `main.py`'s changes don't touch the quoting paths the limit names.
- The clone's `./test` passed everything but the git-hooks check (fresh clone).
- Wrote `readme-limits/readme-limits-r3-on-a776962.patch` in the shared trials folder (sha256 82c78038…f042d). It applies to main's index. I sent slice 3 the path, sha, file list, review record (2 fix rounds, 0 escapes) and a suggested commit message, and asked it for the sha once pushed.

**Files changed:** in the scratch clone: `README.md`, `solution/LICENSE`. In the shared trials folder: the patch. In this checkout: this entry.

**Where it stands:** sent; waiting on slice 3 to land and push it. The test comments wait for the person's "code patches landed".
