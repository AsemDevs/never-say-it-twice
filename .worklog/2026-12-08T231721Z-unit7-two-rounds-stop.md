# Unit 7 stopped after two rounds; units 6 and 7 held

**Their words:** none since the last entry. Unit 7's fix check reported.

**What I did:**
- Unit 7's fix check:
  - fixes 1 (the joined block) and 2 (no ask when the prompt forbids) hold. Fix 3 (only "didn't run" failures) holds for every round 1 noise case, and the long run still asks and keeps the lesson;
  - it confirmed that PostToolUseFailure's `error` holds "Exit code N" plus stdout and stderr, so npm's lines reach the check;
  - it found 1 bug: zsh, the default shell on macOS, prints `command not found: X` (word order reversed), so the "command not found" half never fires there. That's in unit 6's helper, so unit 6's head/grep path has the same gap;
  - notes: npm workspaces and npm 6 print "npm error"/"npm ERR!" lines for any failing script, so ordinary debugging there still asks; and `make test` failing on a missing `python` isn't asked (by design).
- That's a second round with a bug on unit 7, so I stopped and reported to the person with a proposed round 3 (below), instead of fixing on.

**Files changed:** this entry.

**Where it stands:**
- units 6 and 7: held, waiting for the person's call;
- unit 3: waiting on "land notes and marks" in slice 3's session;
- unit 5: queued for slice 3's batch 4.
- Fix rounds: unit 7 has had 2. Unit 6 had 2 checks with nothing open, and now shares unit 7's bug.
