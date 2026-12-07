# Job 6: the review's three findings fixed, fix check started

**Their words:**
- (the goal command) "units 1 and 2 of the job 6 plan committed locally with a clean review, then stop. never push."

**What I did:**
- The reviewer of units 1 and 2 reported two bugs, one bypass and eleven nits. It found them by reading; its guard blocked reproducing them. It confirmed that the grader recognises the probe's real deny, and that the plugin tests don't depend on PATH.
- I fixed the three open findings (fix round 1):
  1. The deny log cut a Bash command to 120 characters before scrubbing it, so a token crossing the cut could survive in the project's `log.md`. It now scrubs first. Regression test added.
  2. Path guards written as a folder (`Edit(shop/platform)`, a trailing `/`) or with `./` were kept but matched nothing. They now read as `<path>/**`. Regression tests added.
  3. A path guard ignored Bash. It now also checks redirect targets and the file words of ordinary file-changing commands (`rm`, `mv`, `sed -i`, `git checkout --`, `cp` destinations and the like). Reads and test runs go through. Regression tests, including one through the hook.
- Recorded the fixes and their reach in DECISIONS.md, "Slice 2's build". The nits are recorded in the review, not fixed.
- `./test`: all passed. Started a fresh `reviewer` for the fix check, on these three fixes only. It hasn't reported.

**Files changed:** `solution/hooks/nsit/guards.py`, `solution/hooks/nsit/main.py`, `tests/test_plugin_guards.py`, `DECISIONS.md`.

**Where it stands:** waiting for the fix check.
- No edits while it runs.
- If it reports nothing open, I make two local commits, unit 1 and unit 2, and stop. Never pushed.
- If it finds something, this is the second round on the same review, and CLAUDE.md says to stop and report.
