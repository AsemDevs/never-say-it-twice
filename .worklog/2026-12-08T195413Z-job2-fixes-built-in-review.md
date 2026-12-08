**Their words:**

one small patch for job 2, a failing test before each fix. one: the search for a moved anchor walks build output, so with a stale dist/bundle.js a deleted name is called moved, not ended. skip dist, build, target, .next, vendor and coverage. two: near main.py line 1109 the end ask reads until from the wrong object. three: near store.py line 244 a task rule's why keeps the learned from a failure text. patch and sha to slice 3

**What I did:**

- Cloned main b30227e into the shared trials folder (`job2-fixes/`), because this checkout holds another session's staged work.
- Fix two, test first. A tag whose `until` has already come has that end dropped as the rule is kept, but the end ask read the tag's `until`, so the rule was kept with no end and never asked about. The new test failed; I changed the check to read the kept item's `until`, and all nine end-ask tests pass.
- Fix three, test first. The task-rule reader ended `why:` only at ` · said:`. The new test failed, with the whole lesson source and the `until` in the why. It now uses the store's existing `_WHY_END` pattern, and all 24 task tests pass.
- Fix one, test first. Two of three new tests failed: a stale `.next/bundle.js` made the anchor "moved", and a bundle over the read limit made the search "unknown". The third guards against over-reach. Now:
  - the six folders, at any depth, are skipped by the anchor's text search;
  - they are skipped by a bare path's namesake search;
  - an anchor's own path in such a folder is still found;
  - the hand-written CLAUDE.md checks are unchanged.
- One DECISIONS line records the person's call and my narrowing.
- `./test`: all seven checks passed (after one ruff formatting fix).
- Wrote `job2-fixes-on-b30227e.patch` (sha256 444985f0…) and started a stand-in review in its own clone. It is still running.

**Files changed:** this entry. In the shared trials folder: the `job2-fixes/` clone, the patch and `review-clones/job2-fixes-r0/`.

**Where it stands:** waiting for the review. Then the patch goes to slice 3.
