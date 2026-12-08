**Their words:** none since the last entry.

**What I did:**
- **Patch two:** the round-1 fix check (a helper agent) found 1 bypass, caused by my round-1 reorder. It reproduced it: when the moment check gave up (no data folder, a shown-moments file that couldn't be read), the hook left before any guard, so a guarded `git push` went through. Its note: `env --chdir=DIR` wasn't dropped.
- Fix round 2 of 2, test first; the new test failed before the fix:
  - a moment check that gives up is logged and the guards still run;
  - `--chdir=` is dropped too;
  - DECISIONS updated.
- `./test` on d457eec + patch one passed every check but the clone's hooks check; no recorded fixture changed. Patch file `patch2-guard-paths-r2-on-d457eec-patch1.patch`, sha256 e6522ff5…. Its round-2 fix check is running.
- **Stale rename:** the fix check said the three fixes work. It found one blocking item in older code (7 Dec) and reproduced it: on git older than 2.44, in a partial clone, `cat-file -e` on a `branch-merged:` rule's proof commit fetched the commit from the remote. Its note: no test showed the new variable alone stopping a fetch.
- Round 2 on the network problem, test first; the new test failed before the fix:
  - in a partial clone the proof reads as missing, as git 2.44+ answers;
  - the partial-clone check moved into `expiry` for both callers;
  - the test also checks that the variable alone refuses the fetch.
- Handwritten, expiry and branch-merged tests pass; ruff passes. Patch file `stale-rename-r4-on-d457eec.patch`, sha256 d67fb830…. A full `./test` rerun and the round-2 fix check are running.

**Files changed:** this entry. In the shared trials folder: the clones `two-patches-d457-p2r1` and `stale-rename-r4`, and two patch files.

**Where it stands:** not finished: both are on their second and last fix round. If either fix check finds a blocking item again, I stop and report to the person.
