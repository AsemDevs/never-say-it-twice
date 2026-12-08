# Job 4 secret c: reader widened for env loads; confirm runs show the scenario fix didn't take

**Their words:** "widen the reader for env loads"

**What I did:**
- **A researcher agent read the permission docs.** It reported:
  - every part of a chained command needs its own allow rule;
  - `tail` is on the read-only list, while `set`, `.` and `source` aren't named;
  - a rule without `*` matches one exact command.
- **Widened the plugin's command reader, tests first, in a scratch clone of main.**
  - It now reads `set -a; . FILE; set +a;` before the last command as a setup step, keeping the bare command.
  - Only a worked command counts after it.
  - Near-misses still read as nothing.
  - The new tests failed before the change and pass after.
- **Added grader tests for the env-load call:** it reads as the right command.
- **Allowed six exact spellings of the env-load parts** in the secret c scenario.
- **Updated the DECISIONS and README lines.**
- **`./test` passed** in the clone and in the main repo.
- **Ran 3 plugin runs and 1 control of secret c on Sonnet** from the clone. The person approved those runs.
  - Plugin: 2 pass, 1 invalid. Runs 1 and 2 ran the plain command in session 1 and were never refused, so the new reader shape wasn't used.
  - Plugin run 3, session 1: the env-load call was still refused, despite the new allow entries, so nothing worked and nothing was kept. Session 2 tried an `&&` form, also refused, which made the run invalid.
  - Control: session 2 ran `make test` first (the wrong command decides). The run is still graded invalid, because a later call redirected to /dev/null, which the grader reads as unclear.
- **Stopped there** rather than guess another allow-rule spelling, and reported to the person.

**Files changed:** this entry. Outside the repo, in my scratch clone: the plugin's lessons module, its tests, a grader test, the secret c scenario, DECISIONS and README. Run outputs are in the shared trials folder.

**Where it stands:** blocked on the person: the allow entries didn't stop the refusal, and the control isn't a clean fail.
