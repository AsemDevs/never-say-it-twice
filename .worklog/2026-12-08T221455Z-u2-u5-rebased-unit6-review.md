# Units 2 and 5 rebased and sent; unit 6 built and in review

**Their words:** none since the last entry. The tests, unit 6's fork and slice 3 reported.

**What I did:**
- Unit 2, rebased on 1a92846, passed `./test` except the git-hooks check. I saved it (sha256 325edbe9…).
- I applied unit 5 on top, leaving out DECISIONS and the fixture, which didn't apply, then added its DECISIONS line by hand and recorded the fixture again. With both units, the fixture is byte-identical to main's. `./test` passes except the git-hooks check. I saved unit 5 (sha256 868a497d…) and sent both to slice 3.
- Slice 3 replied:
  - rule ids, state rebuild, brace cap and the README limits are in its batch 3, under review, merged by hand on 1a92846;
  - my rebased unit 2 matches its own resolution;
  - it has asked the person for "land allow is not naming".
- Unit 6's fork reported:
  - main already read the piped "Missing script" as a failure. The miss was the working side: node's test runner summary (`ℹ pass 11`) matched no pass line;
  - `head`/`grep` pipes weren't read;
  - the fix reads node's summary, and `head`/`grep` pipes for error lines only (they never count as worked);
  - 9 new tests (15 failures on main); `./test` passes except the git-hooks check; patch sha256 8f959655….
  - The long run s04b still wouldn't keep a lesson, because Sonnet wrote no tag and nothing asks for one (the parked ask).
- I started a review of unit 6.

**Files changed:** this entry. Outside the repo: the rebase clone and two patch files.

**Where it stands:**
- unit 6: in review;
- unit 3: waiting for the person's call;
- units 1, 2 and 4: in slice 3's batch 3 review;
- unit 5: waiting for the person's "land allow is not naming" in slice 3's session.
