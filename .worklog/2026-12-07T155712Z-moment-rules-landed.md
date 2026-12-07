**Their words:**

(none since the last entry)

**What I did:**

- The fix-check reviewer reported nothing open on the moment-rules fix. It said it also checked every other user of the task-rules list, and none breaks on a rule with no cue words or no moment.
- I committed moment rules as `8bc897d` (`./test` and the git hooks exit 0) and pushed. CI's `ci` (47859993354) and `check` (47859993394) both succeeded.
- I told the job 4 session that main moved to `8bc897d`. It answered that it will rebase onto `8bc897d`, rerun plugin a and b, update its README and prove the patch on a fresh clone. Then it will send the patch, the sha and the run ids, and it asked me to apply nothing before that.

**Files changed:** none since the last entry (the commit holds the files listed there).

**Where it stands:** moment rules are done. Job 4 is waiting on the other session's hand-over. Next are job 3's d and e templates, scenarios and grader, which the person approved; the runs come once the person says yes, control arm first.
