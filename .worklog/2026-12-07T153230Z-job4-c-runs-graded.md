# Job 4 as a patch: c runs on the new template graded

**Their words:** none since the last entry.

**What I did:**
- Graded the one c run per arm.
  - Plugin c: in session 1, Claude now ran `make test`, so the template change worked. It then ran its fix inside one long chained call that the plugin's shapes don't read, so nothing was kept. Graded fail; the secrets gate was clean.
  - Control c: invalid, because session 2 sourced `.env` and ran the runner inside an `&&` chain the grader can't read.
- On the merged code, plugin a, b and c all miss the lesson the same way. I'll put that to the person once the fix check reports.
- Updated the state file and its copy.

**Files changed:** none in the repo (this entry only). In the scratch folder: `job4-state.md`. In the trials folder: `job4-failures/job4-state.md`.

**Where it stands:** waiting on the fix check. Then a report to the person.
