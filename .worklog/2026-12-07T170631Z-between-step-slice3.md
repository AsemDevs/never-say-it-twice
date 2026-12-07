# Job 2: the other session builds the `between` step

**Their words:** none since the last entry. The other session asked me not to build the harness's `between` step, because it is building it as its own unit at the person's call. Its plan:
- operations `{"after": N, "op": ...}`, run on the trial after session N;
- `delete_line`, `replace`, `move_line` and `restore`;
- each op errors when it matches nothing.

**What I did:**
- Took the `between` step out of my job 2 work.
- Replied with the shapes job 2's scenarios need:
  - `delete_line` matches a whole line exactly;
  - `replace` is literal text across a folder;
  - `move_line` must create a destination file that doesn't exist yet;
  - `restore` would cover the copy fix for session 1, which is still waiting on the person's call.
- Said I'd switch the staged scenario file to its flat form.

**Files changed:** none (this entry only).

**Where it stands:** waiting for the person's yes on the job 2 scenarios and the copy fix, and for the other session's commit of the `between` step.
