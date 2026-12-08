**Their words:**

(answers to my two questions after the job 2 review: "Top level only, own folder kept (Recommended)"; "Wide-scope ask from kept, No CLAUDE.md move into build")

**What I did:**

- The stand-in review of the job 2 patch reported nothing open, with three notes:
  - skipping build folders at any depth could retire a live rule;
  - the wide-scope ask still read `until` and `anchor` from the tag;
  - the hand-written check could point a line at a build copy.
- I asked the person, and they chose all three changes. Fix round 1, each with a failing test first; all four new tests failed before the fix:
  - the six folders are skipped only at the project's top, and never the top folder holding the anchor's own file;
  - the wide-scope ask reads `until` and `anchor` from what was kept;
  - a hand-written line is never pointed at a copy in top-level build output.
- Updated the DECISIONS entry with the person's calls. `./test` passed, after one ruff formatting fix.
- Main moved to 3751c87 (another session's note fix). I three-way applied the patch in a fresh clone (`job2-fixes-r2/`) with no conflicts, and `./test` passed there.
- Wrote `job2-fixes-on-3751c87.patch` (sha256 9caeb7f2…) and started a fresh stand-in to check the round's fixes on that tree. It is still running.

**Files changed:** this entry. In the shared trials folder: the two clones, the patches and two review clones.

**Where it stands:** waiting for the fix check. Then the patch and its sha go to slice 3.
