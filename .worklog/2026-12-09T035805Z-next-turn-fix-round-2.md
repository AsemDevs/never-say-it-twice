**Their words:** (none since the last entry)

**What I did:** The fix check of round 1, by a fresh general-purpose agent briefed with reviewer.md, found:
- round 1's two fixes sound;
- one bug in the new reader shape: it judged the whole output, so a look that prints a log holding another run's "Missing script" or "command not found" line made a command that worked read as not run (`npm run build; cat old-ci.log`). It reproduced four such calls.
- three notes: the docs said the next turn counts only after a yes; a carried failure that fails again in turn 2 wasn't taken on to turn 3; and a failure reminded about in turn 1 gets the reminder again in turn 2.

Fix round 2, in the clone:
- only the output's first non-empty line is judged, since the command runs first, and a missing-script line must name the command's own script;
- a carried failure that fails again becomes this turn's own;
- the docs say the next turn counts whatever the person answers, and name all three test files that pin the shapes;
- the third note is recorded in DECISIONS as accepted, since it's a context line, never a block.

Regression tests were added for the bug's four calls, plus another script's name, and for the repeat failure. The clone's `./test` passes apart from its git-hooks check. A fresh general-purpose agent briefed with reviewer.md is checking round 2's fixes only.

**Files changed:** none in the repo. In the scratch clone: the lessons code, the new test file, docs/how-it-works.md, DECISIONS.md.

**Where it stands:** not finished: in review, fix round 2. It goes to slice 3 once the review has nothing open.
