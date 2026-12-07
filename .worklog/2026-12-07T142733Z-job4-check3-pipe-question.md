# Job 4 as a patch: third fix check, two fixes, one question

**Their words:** none since the last entry. The fix-check report came from a helper agent, not from the person.

**What I did:**
- The third fix-check reviewer (a general-purpose stand-in) reported three findings. It said it reproduced each with a probe script in the scratch folder:
  1. a long line of read-only looks made the shape regex run for 20.9 s, past the hook's 10 s timeout;
  2. a `;` inside quotes split a call in the wrong place;
  3. the `| tail` shape credits a failing command when its output has no error line the plugin knows (TypeScript, Gradle, pytest with `head`).
- Fixed 1 and 2 in the scratch clone, tests first (each seen failing first):
  - the looks are now split at `;` in code, not by one regex over the whole line;
  - a call with quotes and a `;` before its command teaches nothing.
- `./test` passed all seven checks. The count of recorded test runs that fit is unchanged: 27 of 30.
- Rewrote the patch in the trials folder, and updated the state file and its copy.
- Finding 3 changes what a piped call may teach, so it went to the person as a question.

**Files changed:** none in the repo (this entry only). In the scratch folder: the clone (`lessons.py`, the lessons tests), `job4-state.md` and a patch copy. In the trials folder: `job4-failures/job4-learn-from-failures.patch` and `job4-failures/job4-state.md`.

**Where it stands:** waiting for the person's call on piped calls; then the next fix check, the scored rerun, the README and the fresh-clone proof.
