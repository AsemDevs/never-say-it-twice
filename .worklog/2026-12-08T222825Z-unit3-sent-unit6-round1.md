# Unit 3 sent; unit 6 round 1 fixed, fix check running

**Their words:** none since the last entry.

**What I did:**
- Unit 3:
  - rebased on 1a92846, `./test` passed except the git-hooks check;
  - I sent the patch to slice 3 (sha256 e80ea2ca…) with the person's words and the two known limits;
  - slice 3 has asked the person for "land notes and marks", for its batch 4 with allow-is-not-naming, which the person has approved there.
- Unit 6's review found 2 bugs, both able to record a working command as failed: grep's arguments ran past the line break, and grep's kept error-worded lines read as failures. It also left 2 notes: `X | head; Y` changed reading, and node's cancelled tests weren't counted. I fixed all four in the clone:
  - grep's arguments now stop at the line's end;
  - head and grep are read only for "didn't run" lines (npm ERR!/npm error, Missing script:, command not found);
  - a `;` part with head or grep is no shape, as before;
  - `ℹ cancelled N` is a failure line.
- I added a regression test per finding. All fail on the original patch, and the full suite passes on the fixed code. I updated DECISIONS and README, saved the patch (sha256 5e77ced3…), and started a fresh fix check.
- Unit 7's fork is still running its suite. It was built on the original unit 6 and will need rebasing.

**Files changed:** this entry. Outside the repo: unit 6's clone and patch.

**Where it stands:**
- unit 6: fix check running (round 1);
- unit 7: building;
- units 1–5: with slice 3 (batch 3 in review, batch 4 waiting on the person's word there).
