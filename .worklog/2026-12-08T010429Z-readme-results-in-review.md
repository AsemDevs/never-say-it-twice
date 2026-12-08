**Their words:**

(none since the last entry)

**What I did:**

- The job 4 session sent the missing fail causes, from looking only:
  - job 2 expiry c: the rule was scoped to one file while session 2 worked in a new file;
  - job 3 scope c: `books/**` again;
  - job 3 scope d: one tag without `add`, and two kept project-wide instead of as a task rule.
- I rewrote the README's "How it was tested" with the final set's per-job results on `5b5008d`, the pass rule, what "invalid" means, and the cause of every fail. Haiku is given apart.
- I removed a "no secret kept in any run" line I'd drafted, because the run records I read don't show the secrets gate.
- `./test` passed and `./check` has no FAIL. I started a reviewer to check every number against the table and the control-run claim; it is still running.
- More of the job 4 session's work-log entries appeared in this repo's `.worklog/`; I left them as they are.

**Files changed:** uncommitted: `README.md`.

**Where it stands:** waiting for the README reviewer, the scrubber fix and the replace-form unit.
