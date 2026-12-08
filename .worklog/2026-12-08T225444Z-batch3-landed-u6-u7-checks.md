# Batch 3 landed; unit 6's last fix and unit 7 in checks

**Their words:** none since the last entry.

**What I did:**
- Unit 6's fix check found nothing open. Its first note: grep on logs (`docker logs | grep npm`, `gh run view --log`, `kubectl logs`) read another process's npm errors as the piped command failing. With unit 7's ask, that would invite a false lesson. I tied the markers to the piped command (npm lines only for npm, npx, yarn or pnpm; "command not found" only for the command's own program), and stopped reading a grep given a file. I added two regression tests, updated DECISIONS, fixed two format slips, and `./test` passes except the git-hooks check.
- Slice 3's batch 3 landed as ec7ca03, with rule ids, the state rebuild, the brace cap and the README limits.
- Unit 7's fork reported it built on the old unit 6: 6 tests, `./test` passing. I rebased both onto ec7ca03: unit 6 as a scratch base commit, then unit 7 on top. `./test` passes except the git-hooks check. Patches: u6-pipe-failure-on-ec7ca03.diff (sha256 4cd44ac2…), u7-unpaired-ask-on-u6.diff (sha256 fa2db477…).
- I started two agents: a second fix check on unit 6's last change, and unit 7's review. The review is to measure how often the ask would fire on recorded eval sessions.

**Files changed:** this entry. Outside the repo: the clones and patch files.

**Where it stands:**
- units 6 and 7: in checks;
- unit 3: in slice 3's batch 4, waiting for the person's "land notes and marks" there;
- unit 5: in slice 3's batch 4, approved;
- units 1, 2 and 4: landed in ec7ca03.
