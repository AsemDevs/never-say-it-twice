**Their words:** none since the last entry.

**What I did:**
- The fix-check reviewer on the extensions clone found nothing open. It left two notes, which I left as they are: the scope row is a summary (a few edge cases keep the scope unchanged), and the guard ask comes only for a prompt the word list nominates.
- The clone's `./test` after the fixes passed everything but the git-hooks check, which fails in any fresh clone.
- I wrote `extensions-table/extensions-table-r2-on-a9ae3c2.patch` into the shared trials folder (sha256 265ea8fd…0d76b, README.md and DECISIONS.md). It applies to main as it stands now (`feea8d8`), on its own and after the eval-results patch, and the eval-results patch still applies to `feea8d8` too.

**Files changed:** the patch in the shared trials folder; this entry.

**Where it stands:** both patches are ready for slice 3. The test comments wait for the person's "code patches landed".
