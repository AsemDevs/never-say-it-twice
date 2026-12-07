# A merged branch ends its rule by itself: plugin side built, eval variant to approve

**Their words:** "new unit first, ahead of mid-turn tags, and it changes my yes A call: a rule that lasts until a branch is merged must end by itself when main holds that branch's work, fast-forward and merge commit both. a branch with no commits of its own must not count. ask only when the plugin cannot tell. add a job 2 variant with a real merge between sessions. after that, yes MessageDisplay probe"

**What I did:**
- **Asked the advisor before building.** My first idea, recording the branch's tip whenever it was seen outside main, would count a branch cut from `develop` with no commits of its own. It suggested recording proof of the branch's own work instead, and checking each graph slice 3's reviews had found.
- **Saved the end-text work** as its own patch, against the scope move as handed over.
- **Started a third scratch clone:** main at the landed job 2 commit, plus only the scope-move patch.
- **Built the unit test-first** (a new test file, 27 tests, against real git repos):
  - main is local and remote-tracking `main`/`master` and each remote's default branch, never what's checked out;
  - the proof of a branch's own work is a commit only that branch reaches, recorded in `state.json` at each Stop and session start while the branch is outside main;
  - the rule ends when that proof is in main, by a fast-forward or a merge commit, even after the branch is deleted;
  - a branch with no work of its own never counts;
  - the plugin asks only when it can't tell.
- **Ported seven of slice 3's landed branch tests.** They used a repo with no main, where the plugin now asks. Each still asserts the result is never "met".
- **Replaced the "yes A" bullet in DECISIONS §9** with the person's new call, the design (*mine*) and its known limits. Updated the module docstring.
- `./test` in the clone: all seven checks pass.
- I did not build the eval variant: the person sees its scenario first.

**Files changed:** this entry in the repo. In the third scratch clone: `expiry.py`, `main.py`, `store.py`, `DECISIONS.md`, a new branch-merged test file, and the expiry tests.

**Where it stands:** waiting for the person's approval of the job 2 e scenario. Then the harness steps, grader and scenario, the review, the runs and the hand-over. After that, the `MessageDisplay` probe (approved).
