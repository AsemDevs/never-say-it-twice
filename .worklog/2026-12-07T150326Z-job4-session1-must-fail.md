# Job 4 as a patch: session 1 must hit the failure, variant c's helper hidden, b and c rerun

**Their words:**

> yes invalid when session 1 never ran the failing command. c is guessable for a reason: its makefile has python3 on one line and bare python on the next, so the bug shows. call the settings helper without naming an interpreter, then rerun b and c.

**What I did:**
- Grader, test first (the new case failed in both arms before the change):
  - a job 4 run in which session 1 never ran the failing command is now invalid in both arms;
  - I moved the network grader's "ran the failing command" loop into one shared helper, so both graders use it.
- Variant c's template: the settings helper is now an executable shell script, `tools/show_settings`, and the Makefile calls it without naming an interpreter. Only the bare `python` line names one now.
- Checked the helper in a scratch copy with a fake `.env`: it prints the secret line, then `make test` fails on the bare `python` as before.
- `./test` passed all seven checks. Saved the patch, which keeps the helper's execute bit.
- Regraded variant a with the new grader: control fail, plugin pass with the lesson kept. Its spec didn't change, so a regrade is valid.
- Started the b and c reruns in both arms, in the background.
- Updated the state file and its copy.

**Files changed:** none in the repo (this entry only). In the scratch folder: the clone (`evals/grade.py`, the job 4 grader tests, the echo template's Makefile and helper) and `job4-state.md`. In the trials folder: `job4-failures/job4-learn-from-failures.patch` and `job4-failures/job4-state.md`.

**Where it stands:** not finished. The b and c reruns are going. Then grading, the README and the fresh-clone proof.
