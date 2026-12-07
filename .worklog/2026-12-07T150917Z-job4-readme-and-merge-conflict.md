# Job 4 as a patch: c invalid again, README written, the patch conflicts with latest main

**Their words:** none since the last entry.

**What I did:**
- Graded the one c rerun. It was invalid in both arms: session 1 again ran the Makefile's recipe line directly and never `make test`. Per the person's call, I scored without c.
- Regraded variant d with the final grader. The final set:
  - a: control fail, plugin pass;
  - b: control fail, plugin pass;
  - d: plugin pass;
  - secrets gate clean throughout.
- Wrote the README in the trials folder. It covers:
  - how to apply the patch and what it does;
  - the person's calls, quoted;
  - what's mine to record;
  - the text for the evals README and the spec;
  - the results, the shape count and the known limits;
  - the list of changes no reviewer has seen yet.
- Tried the patch on a fresh clone of the latest main, which has moved on since the patch's base. It conflicts in the plugin's main hook file.
  - Most of the conflict is text.
  - One part is a design question: main now keeps a guard only when the person's words forbid something, which would drop every job 4 lesson's guard.
- Stopped to ask the person, with a proposal: a lesson from a failure keeps its guard.
- Updated the state file and its copy.

**Files changed:** none in the repo (this entry only). In the scratch folder: `job4-README.md`, `job4-state.md`, and a proof clone. In the trials folder: `job4-failures/README.md` and `job4-failures/job4-state.md`.

**Where it stands:** blocked, waiting for the person's call on lesson guards. Then the merge, the re-proof and possibly a/b reruns.
