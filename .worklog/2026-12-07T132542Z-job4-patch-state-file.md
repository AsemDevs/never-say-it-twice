# Job 4 as a patch: built, first evals, state file for a clear

**Their words:**

> yes job 4 runs from the clone. don't wait for the hardening, start now on the pushed main and pull the hardening in when i tell you it is pushed.

> context is at 86 percent. when the reviewer reports, write a state file in your scratch folder with what is done, what is left and the next command, commit your clone and give me the file name so i can clear you.

> don't wait for the reviewer, write the state file now and commit your clone. add the reviewer's findings to it when they come.

The person also answered three questions in the question dialog:
- "Add echo (Recommended)": allow `Bash(echo *)` in job 4's scenarios;
- "Strip trailing echo (Recommended)": drop a trailing `; echo "…$?…"` before the plain-call check;
- "Read it in order (Recommended)": a chain of plain commands, each followed by such an echo, is read in order, the first deciding.

**What I did:**
- Built job 4 in this session's scratch clone of the pushed main (`16f1b40`), tests first:
  - a new `lessons.py`;
  - PostToolUse and PostToolUseFailure hooks;
  - the lesson source;
  - the deny that names the working command;
  - §13 retiring, linked by `tool_use_id`;
  - the shared retire path in the store.
- Added job 4's grader parts and a `nothing_kept` grader with tests, and moved the staged job 4 templates and scenarios into the clone.
- `./test` passed all seven checks in the clone at the last check.
- Three probe runs on `claude-sonnet-5-5`, not scored. They showed Claude hiding exit codes (`; echo "exit=$?"`, `| tail -40`) and running both commands in one call. I asked the person three questions (above), and made the plugin read echo chains and error lines in piped output (*mine*).
- Ran job 4's scored set once from the clone, as approved:
  - control: a graded pass by a grader gap of mine, b failed, c passed for real (the runner shows the bug, so it can be guessed);
  - plugin: a failed (the reminder fired on a `cat` and was used up), b failed (a chain the plugin doesn't read to the end), c passed with a clean secrets gate, d was invalid.
  - These need plugin fixes, and two calls from the person on the template and the grader, before a rerun.
- Started a general-purpose agent as a stand-in reviewer on the clone. It hasn't reported yet.
- Wrote the state file, as the person asked. Tried to commit the clone: its pre-commit gate refused ("no review has finished on this clone"), and I didn't get around it. The patch, refreshed, and a copy of the state file are in the trials folder's job 4 folder.
- Slips: one `cd` (earlier) and two shell-variable commands, refused by the guard.

**Files changed:** none in the repo (this entry only). In the scratch folder: the clone's changes and `job4-state.md`. In the trials folder: `job4-failures/job4-learn-from-failures.patch` and `job4-failures/job4-state.md`.

**Where it stands:** not finished. Waiting on the reviewer's findings, which go into the state file, and on the person's calls on the template and the grader.
