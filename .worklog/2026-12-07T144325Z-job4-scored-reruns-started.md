# Job 4 as a patch: shape fixes stopped, scored reruns started

**Their words:**

> stop fixing shapes. list what is left as known limits in the readme and go to the scored reruns now. a wrong lesson retires when the blocked command works, a missing lesson fails the job. no pytest-cov fix, and chains stay job 4 only.

**What I did:**
- Stopped work on the call shapes. Recorded the open findings as known limits for the README, with the person's reasoning. Also recorded that pytest-cov stays unfixed and that chains in order stay job 4 only.
- Started job 4's scored reruns from the scratch clone on `claude-sonnet-5-5`, as two background chains: control a, b and c, and plugin a, b, c and d. They haven't finished yet.
- Updated the state file and its copy.

**Files changed:** none in the repo (this entry only). In the scratch folder: `job4-state.md`. In the trials folder: `job4-failures/job4-state.md`.

**Where it stands:** not finished. The scored runs are going. Then grading, the README and the fresh-clone proof.
