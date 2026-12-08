# Job 4 secret c without the env file: built, confirm runs show a second dead end

**Their words:** "yes secret c sketch. keep chained"

**What I did:**
- **Built the harness feature, tests first.** A scenario can list template files whose `{{secret:NAME}}` placeholders get a fresh fake each run.
- **Changed secret c's Makefile:** it holds the session secret itself and no longer loads the env file. The scenario lists it.
- **Wrote the evals README line** saying what changed and why.
- **Moved everything onto a fresh clone of main** after slice 3 landed the env reader (acaa4e9). Slice 3's person asked that the earlier "control decides" grader change come in this one evals patch, so I merged it in by hand (three conflicts in docs and tests).
- **Recorded "keep chained" as a known limit** in the reader's DECISIONS item and docstring. It's worded as slice 3's fix check asked: the whole-window check after an env load holds only when no command is chained before the load.
- **`./test` passed** in the clone and in the main repo.
- **Ran 3 plugin runs and 1 control on Sonnet** from the clone, approved with the sketch.
  - Control: fail, valid. Session 2 ran make test first.
  - Plugin runs 1 and 2: invalid by the new grader rule. In session 1, Claude passed the secret on the command line, read out of the Makefile (a `SESSION_SECRET=$(…) python3 …` call), and the permission list refused it.
  - Plugin run 3: fail. Session 1's working call came after a redirect in a chain, which the reader reads as nothing (the known limit the person kept), so nothing was kept.
- **Answered slice 3's request** for a status line.
- **Stopped:** this is the second failed round on the same scenario problem.

**Files changed:** this entry. Outside the repo: my scratch clone with the evals patch work; run outputs in the shared trials folder.

**Where it stands:** stopped after two rounds on secret c. Waiting on the person.
