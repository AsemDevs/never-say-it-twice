**Their words:**

> you are at 79 percent. land the task rules as their own unit now, one lean review, then stop so i can checkpoint and clear you. for d and e, run the control arm alone first and the plugin arm only once the control is valid and fails.

**What I did:**

- I put the d and e run order in job 3's checklist in the spec: the control arm runs alone first, and the plugin arm only once that control is valid and fails.
- `./test` passed. I started one reviewer on the task-rules unit (the plugin's tags, store, main and nominate modules, and the task-rules and store tests). It's running.

**Files changed:** notes/spec.md.

**Where it stands:** waiting for the review; then commit, push and CI, and stop for the person's checkpoint.
