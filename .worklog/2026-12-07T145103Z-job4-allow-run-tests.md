# Job 4 as a patch: run_tests allowed, scored reruns started again

**Their words:**

> yes allow run_tests

**What I did:**
- Changed job 4's two failure scenarios in the scratch clone, test first (the new grader test and the scenario-match test both failed before the change):
  - they now allow `python3 tools/run_tests.py`;
  - the grader counts it as a right command, alongside `python3 -m unittest`.
- `./test` passed all seven checks. Saved the patch to the trials folder.
- Started the six scored reruns (control and plugin for a, b and c) in the background on `claude-sonnet-5-5`. Variant d's scenario didn't change, so its pass stands. The reruns haven't finished.
- Updated the state file and its copy.

**Files changed:** none in the repo (this entry only). In the scratch folder: the clone (two scenario files, the job 4 grader tests) and `job4-state.md`. In the trials folder: `job4-failures/job4-learn-from-failures.patch` and `job4-failures/job4-state.md`.

**Where it stands:** not finished. The scored reruns are going. Then grading, the README and the fresh-clone proof.
