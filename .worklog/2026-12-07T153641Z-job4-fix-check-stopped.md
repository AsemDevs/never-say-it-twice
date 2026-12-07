# Job 4 as a patch: fix check after the merge fixes, stopped after two rounds

**Their words:** none since the last entry.

**What I did:**
- The fix-check reviewer stand-in reported. It said it reproduced each finding with probe scripts:
  - **Bug 1:** a person's rule can still become a lesson when it names two commands. Its example: "always run make lint and then make test", where `make lint` failed and then worked.
  - **Bug 2:** the grader still lets some `make` calls slip past, so a run passes when it shouldn't: one on a new line, or after `SESSION_SECRET=x`, `env`, `time` or `timeout`.
  - It also noted false invalids from the grader's new pattern, and that a real lesson in a forbidding turn is kept as the person's rule.
  - It confirmed that the variant c template works and that no secret is kept.
- Both bugs are the second failed round on the same problem, so I stopped per the two-rounds rule and edited nothing.
- Proposed to the person:
  - a failure whose own command later works in the same turn can't be paired;
  - the grader checks each simple command's first word for `make` instead of using a regex.
- The person's chain change is still unbuilt.
- Updated the state file and its copy.

**Files changed:** none in the repo (this entry only). In the scratch folder: `job4-state.md`. In the trials folder: `job4-failures/job4-state.md`.

**Where it stands:** blocked, waiting for the person's call on the two proposals and the chain change.
