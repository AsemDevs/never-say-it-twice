# Job 4 as a patch: hardening pulled in, two calls recorded

**Their words:**

> yes read chains in order. yes python template, but it only fails where there is no bare python, so the runner should check that first and mark the run invalid otherwise. the hardening is pushed, pull it in.

**What I did:**
- Pulled the pushed hardening (`bf81355`) into the scratch clone. I stashed the staged job 4 work, fast-forwarded, and popped the stash. There were no conflicts, since the hardening touches none of job 4's files. The clone's `./test` then passed all seven checks.
- Rebuilt the patch in the trials folder's job 4 folder against the new base.
- Recorded the person's two calls in the state file, with their words, as work to build tests first:
  - the grader reads `;` chains in order;
  - the template runs a bare `python`, and the runner first checks that no bare `python` is on PATH and marks the run invalid if there is one.
- Set the state file's next steps:
  1. the reviewer's five bugs;
  2. the two calls;
  3. a fresh fix check;
  4. asking the person before the scored rerun.
- Copied the state file to the trials folder.
- No plugin or grader code changed this round.

**Files changed:** none in the repo (this entry only). In the scratch folder: the clone, fast-forwarded, and `job4-state.md`. In the trials folder: `job4-failures/job4-learn-from-failures.patch` and `job4-failures/job4-state.md`.

**Where it stands:** not finished. Five reviewer bugs and the two approved changes are still to build, and the state file is ready for a clear.
