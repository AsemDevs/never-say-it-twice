**Their words:**

ultracode for the review step only: several independent reviewers on the job 5 patch, each on a different angle, every finding verified before you report it. read only, no eval runs, bugs and bypasses only

**What I did:**

- I saved the job 5 patch's code diff to a file in my scratch folder: the plugin, the tests, the `clean` grader and the scenario, 2,789 lines.
- I added the grader to the review's scope, beyond the lean-review rule's plugin code and tests, because a grader bug would mis-score job 5.
- I started a workflow with five read-only reviewers, one per angle:
  - proposals and CLAUDE.md;
  - the store and dedupe;
  - guards and tags;
  - secrets, the exit-0 step-aside, no network, Python 3.8;
  - the grader.
- Each finding goes to its own skeptic, who tries to refute it with a reproduction script.
- They are stand-ins on the default agent, not the repo's reviewer agent, so no review verdict is recorded anywhere. The brief says:
  - change nothing in the clone;
  - no `./test`, no verdict command, no eval runs, no work log;
  - repro scripts only in a scratch folder;
  - bugs and bypasses only.
- The job 5 docs wait until the review is done, since nothing gets edited while reviewers run.

**Files changed:** none in this checkout except this entry.

**Where it stands:** waiting for the review workflow to finish.
