# Folder change: Sonnet runs in, patch sent to slice 3

**Their words:** none since the last entry. The Sonnet runs finished.

**What I did:**
- 24 Sonnet runs in the folder clone (with the quote refusal too). 23 passed:
  - expiry a, c and e: 3/3 each; expiry b: 2/3;
  - job 3 scope a, b, c and d: 3/3 each.
  - The expiry b fail, run 3: Sonnet itself kept the rule for `shop/**` with an anchor on `/legacy/orders`. The harness's restore of orders.py removed that text, so the rule retired by its anchor at the start of session 2. Nothing was widened in that run.
  - The told line fired in 2 of the 24 runs, both passes.
- I saved the unit as `envload/folder-change.diff` (sha256 386537c6…), leaving out the quote refusal's files. Main is now bb602a0, where the quote refusal has landed; in a fresh clone the patch applies there and `./test` passes, except the clone's git-hooks check.
- I sent the patch to slice 3 with the person's calls, the review history and the eval results. The separate Haiku limit patch is replaced by this unit's README line and won't be sent.

**Files changed:** this entry. Outside the repo: the patch file in the shared trials folder.

**Where it stands:** with slice 3 to land. Unit report: `./test` (clone) passed except the clone's git-hooks check; no commit here; reviewer: round 1 found 2 bugs and 1 note, all fixed, fix check nothing open; fix rounds: 1; escapes: none.
