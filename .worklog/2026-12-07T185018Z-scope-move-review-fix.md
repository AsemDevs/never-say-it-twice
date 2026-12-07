# Scope move: the review found one bug; fixed, and the fix check is running

**Their words:** none since the last entry.

**What I did:**
- **The general-purpose reviewer reported 1 bug, no bypass, and 3 notes.**
  - The bug: a file of the same name in another folder counted as a renamed folder, so the scope widened to a whole folder (for example, `src/**` from a move to `src/index.ts`).
  - The notes:
    - a new path with glob characters becomes a literal glob;
    - a failure between the two file writes leaves the rule twice;
    - `add` takes no lock, while the move now rewrites rule files.
- **Fixed the bug test-first.** A glob carries across only for a real folder rename: same depth, same path below the folder, and no file left in the old folder. Any other move adds the new file's exact path.
- **Took note 1 too:** a new path with glob characters leaves the scope as it is.
- **Notes 2 and 3** go into the hand-over README as known limits.
- `./test` in the clone: all seven checks pass.
- Updated DECISIONS §10 in the clone.
- **Started a fresh general-purpose agent for the one fix check.** It is still running.
- Earlier in this stretch, I ran `./test` in the main repo for the stop hook. It failed on the other session's in-progress job 2 fixes: first on unit tests, then on the format check. I touched none of those files.

**Files changed:** this entry in the repo. In the scratch clone: `store.py`, the scope-move tests and `DECISIONS.md`.

**Where it stands:** waiting on the fix check. Then: one control and one plugin run of job 2 c, and the patch rebased onto job 2 once it lands.
