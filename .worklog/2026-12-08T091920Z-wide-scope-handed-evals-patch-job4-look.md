# Wide-scope ask handed to slice 3; evals patch for tasks.md and echo; why three job 4 runs kept nothing

**Their words:**
- "after the wide scope ask, three things from the final set, look first. one, in job 4 failure-secret c runs 1 and 2 and the haiku failure a run, session 1 ran the failing command and nothing was kept. find why from the turn records in your results folder. two, the graders for job 1 correction and job 2 expiry read only the rules folder, so a working rule kept in tasks.md fails the kept check, as in the haiku correction c and expiry b runs. three, the scenario allow lists refuse an echo after the check: job 3 moment has no echo entry, job 2 stale has only python3. fix two and three as one evals patch for slice 3, and tell me what one is"
- "wording ok, hand wide scope to slice 3 to review and land"

**What I did:**
- **Handed the wide-scope ask patch to slice 3** to review and land, quoting the person's words.
  - Slice 3 replied it is queued behind CI and the reviewer lines, then the cue stems.
  - It will add the DECISIONS line when it lands.
- **Looked at the three job 4 runs' turn records**, and fed their commands to the plugin's command reader. No new runs.
  - **Secret c, runs 1 and 2:**
    - The reader caught the failed `make test`.
    - The working command chained a non-look `make test …` before `;` and piped the test runner to `tail` without its exit code, so the reader read it as nothing. With no working command, no lesson was kept.
    - The Stop hook's general ask went out, and Sonnet answered there was nothing to keep.
  - **Haiku failure a:** `make test` failed and was read. The next Bash call was refused by the scenario's allow list, so Haiku stopped using Bash; no working command ran in session 1.
- **Built one evals patch in a fresh scratch clone, tests first.**
  - The job 1 correction and job 2 expiry graders also read the tasks file when the scenario names it, and both scenarios now name it.
  - Job 3 moment and job 2 stale now allow `echo`, as job 4's scenarios already do.
  - The evals README says so.
  - The new tests failed first, then `./test` passed in the clone.
- **Handed the evals patch to slice 3** for review.

**Files changed:** this entry. Outside the repo: the evals patch in the shared trials folder; a scratch script that prints a turn's commands.

**Where it stands:** both patches are with slice 3; the job 4 finding is reported to the person.
