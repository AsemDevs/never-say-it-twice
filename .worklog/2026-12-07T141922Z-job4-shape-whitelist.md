# Job 4 as a patch: shape whitelist, count, third fix check started

**Their words:**

> yes shape whitelist. two checks: an exit code echoed after a pipe is the pipe's last command, not the test's, so don't trust it. and before the fix check, count how many bash calls in our recorded runs fit the shapes, so we know the plugin still learns from what claude really types.

(The person also ran /effort, setting effort to medium.)

**What I did:**
- In the scratch clone, replaced the plugin's guessing about which command a Bash call ran with a fixed list of shapes (`lessons.read_call`). Any other call teaches nothing.
- After a pipe, the output decides. An echoed exit code there is set aside, and a non-zero one means nothing is learned, as the person asked.
- Tests: table tests of the shapes and of calls that teach nothing. I wrote this round's code before its tests; only the last addition (looks piped to looks) was seen failing first.
- `./test` passed all seven checks.
- Wrote `evals/lesson_shapes.py` and ran it over the recorded runs: the clone's job 4 runs and the main checkout's job 1 and job 6 runs, read only.
  - 50 calls were refused before running and are left out.
  - Of 30 test runs that ran, 27 fit the shapes.
  - The three that don't: a `grep -v` filter of make's output, a look with escaped quotes before a unittest run, and a multi-line `python3 -c` script.
- Rewrote the patch in the trials folder and started a fresh stand-in reviewer for the third fix check, bugs and bypasses only. It hasn't reported yet.
- Updated the state file and its copy.

**Files changed:** none in the repo (this entry only). In the scratch folder: the clone (`lessons.py`, `main.py`, the lessons tests, the new `evals/lesson_shapes.py`), `job4-state.md` and a patch copy. In the trials folder: `job4-failures/job4-learn-from-failures.patch` and `job4-failures/job4-state.md`.

**Where it stands:** not finished. Waiting on the third fix check, then the scored job 4 rerun, the README and the fresh-clone proof.
