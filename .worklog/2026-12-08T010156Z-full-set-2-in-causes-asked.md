**Their words:**

(none since the last entry)

**What I did:**

- The docs reviewer reported nothing open. I committed the night's calls and the held verb list as `e0f3977` (`./test` and `git commit` exit 0) and pushed. CI's `ci` (47958576857) and `check` (47958577087) both succeeded.
- The job 4 session reported the full set on `5b5008d`:
  - 19 Sonnet variants pass;
  - under 2 of 3: job 3 moment e 1/3 (two invalid: the scenario's permission list), job 3 scope b 1/3 (2/6 in reruns: the model scoped `books/**`), and job 4 failure secret c 0/3 (a scenario limit);
  - job 3 scope c 4/6 and d 3/6, for the person;
  - Haiku apart: 11 would pass, 10 would fail, 4 invalid.
  - I read its table in the trials folder.
- For the README's per-job results with fail causes, I asked that session for the causes it didn't give: job 2 expiry c run 1, and the scope c and d fails. I asked it to look only.
- A work-log entry from the job 4 session, about the full set's causes, appeared in this repo's `.worklog/`. I left it as it is.

**Files changed:** `e0f3977` (`DECISIONS.md`, `notes/spec.md`).

**Where it stands:** waiting for the missing fail causes, then the README results unit; also the scrubber fix and the replace-form unit from finishing.
