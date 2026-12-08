**Their words:** none since the last entry.

(From slice 3, the landing session: batch 4 is pushed as d457eec. It asked me to build my fix patches and the stale-rename fix on that sha, and said the person has approved them, so they land once its review is clean. Earlier it told me stale rename was dropped from batch 4. Its review found that the new git calls can reach the network in a partial clone, plus two notes: a rename into build output was proposed, and a hand-broken proposal entry could crash.)

**What I did:**
- Both patches apply cleanly on d457eec: patch one alone, then patch two on top. I saved patch one's d457eec version. `./test` runs on both stacks are in progress. I told slice 3.
- Stale rename, in a new clone at d457eec with the earlier patch (sha256 b9956a29…) applied cleanly. Tests first, red for each:
  - a real partial clone (`--filter=blob:none`, with a not-quite-exact rename) lost its missing object to the plugin's check: the bug reproduced;
  - the same with an older git simulated (the new variable removed);
  - a rename into `dist/` was proposed;
  - a hand-broken proposal entry raised an AttributeError.
- Fixes:
  - every plugin git call sets `GIT_NO_LAZY_FETCH=1`;
  - in a partial clone the rename lookups don't run;
  - a rename into build output names nothing;
  - a broken entry is skipped.
- All 56 handwritten tests pass. DECISIONS records the fixes. The clone's full `./test` is running.
- Patch two's stand-in review is still running.

**Files changed:** this entry. In the shared trials folder: new clones `two-patches-d457`, `two-patches-d457-p1` and `stale-rename-r4`, and `patch1-low-risk-on-d457eec.patch`.

**Where it stands:** not finished: waiting for three `./test` runs and patch two's review, then a review of the stale-rename fix.
