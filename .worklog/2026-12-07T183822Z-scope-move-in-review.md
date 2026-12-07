# The scope move, built and in review

**Their words:** "go on with the scope move"

**What I did:**
- **Fixed a diff base** in my scratch clone: the job 2 tree, as handed over, so this unit's patch stays apart from job 2's.
- **Refactor first:** pulled the code that finds and removes a rule's block out of the retire path, into two helpers. The clone's `./test` passed all seven checks before and after.
- **Asked the advisor before building.** It pointed out that the anchor's new file may be a caller, a test or a comment, so a scope that simply followed it could stop a rule loading where it still applies. I took its rule: the new place joins the scope, and an old glob leaves only when no file on disk matches it any more.
- **Wrote the tests first** (19 in a new test file), and saw them fail.
- **Built the move:**
  - a renamed folder carries the glob across;
  - any other move adds the new file's exact path;
  - the rule keeps its id and goes to the file for its new glob set;
  - the old file goes when it has no rules left, and the pointer in `project.md` follows;
  - SessionStart tells Claude the new scope.
- **Recorded the details as mine in the clone's DECISIONS §10,** including why the move also happens at once after an Edit or Write.
- `./test` in the clone: all seven checks pass.
- **Started a general-purpose agent to review the unit,** under the reviewer rules, writing no mark file. It is still running.
- **Messages from the other session:** it has applied the job 2 patch in the main clone, and its reviewer is reading it. I made no change there apart from this entry.

**Files changed:** this entry in the repo. In the scratch clone: `store.py`, `expiry.py`, `main.py`, `DECISIONS.md` and the new scope-move test file.

**Where it stands:** not finished. The reviewer is running. After it: fixes if needed, one control run and one plugin run of job 2 c on the final code, then the patch and hand-over to the other session.
