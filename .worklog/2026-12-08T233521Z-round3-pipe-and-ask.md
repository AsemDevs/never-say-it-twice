# Round 3 for units 6 and 7

**Their words:** "third round pipe and ask"

**What I did:**
- In the shared clone (unit 6 as the scratch base commit on ec7ca03, unit 7 on top), unit 6's `_did_not_run`:
  - now matches zsh's `command not found: X` as well as bash's wording;
  - `_DID_NOT_RUN` is narrowed to `missing script:` and npm's "could not determine executable to run": a bare `npm error`/`npm ERR!` line no longer counts.
- I amended both changes into the base with their tests (zsh and bash wording; npm 6's ELIFECYCLE and a workspace's Lifecycle failure read as nothing) and the DECISIONS wording.
- Unit 7 gained tests: a zsh not-found failure is asked about; npm 6 and workspace failures of a test on the code aren't.
- I fixed two lint/format slips and moved the last one into the base so unit 7's diff holds none of it.
- `./test` passes except the git-hooks check. Patches: u6-pipe-failure-on-ec7ca03.diff (sha256 7a2db3f3…), u7-unpaired-ask-on-u6.diff (sha256 b541456e…).
- I started one fresh fix check covering both units' round 3 changes.

**Files changed:** this entry. Outside the repo: the clone and patch files.

**Where it stands:**
- units 6 and 7: round 3 fix check running;
- unit 3: waiting on "land notes and marks" in slice 3's session;
- unit 5: queued for slice 3's batch 4.
