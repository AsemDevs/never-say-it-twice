# Unit 6 checked clean; unit 7 round 1 fixed and narrowed

**Their words:** none since the last entry.

**What I did:**
- Unit 6's second fix check found nothing open. Its notes are all on the safe side: grep options with a separate value, paths and `env` prefixes, and yarn/pnpm's own error lines aren't read. I corrected the DECISIONS wording that overclaimed yarn and pnpm, by amending the scratch base commit in the shared clone after unit 7's review ended.
- Unit 7's review found 2 bugs and a noise note:
  - the unpaired ask took the place of job 5's said-twice guard ask;
  - in a turn whose prompt forbids, the answer was kept as the person's rule with no guard;
  - the ask fired in ordinary debugging (a narrow test fails, the full suite passes).
- My fixes (round 1):
  - the two asks now go in one block;
  - no ask when the prompt forbids;
  - as *mine*, the ask is limited to failures whose output says the command itself didn't run: each failure in the turn record now carries a `didnt_run` flag from unit 6's `_did_not_run`, and the loader keeps it.
- I added 4 regression tests. The 3 for the fixes fail on the original patch, and all 10 pass now. `./test` passes except the git-hooks check. I updated DECISIONS and README.
- Patches: u6-pipe-failure-on-ec7ca03.diff (sha256 fca345cd…), u7-unpaired-ask-on-u6.diff (sha256 305d212f…).
- I started a fresh fix check on unit 7, asking it to confirm what PostToolUseFailure's `error` field really holds, since the flag depends on it.

**Files changed:** this entry. Outside the repo: the clone and patch files.

**Where it stands:**
- unit 6: reviewed, nothing open; goes to slice 3 with unit 7;
- unit 7: fix check running (round 1);
- unit 3: waiting on the person's "land notes and marks" in slice 3's session;
- unit 5: queued for slice 3's batch 4.
