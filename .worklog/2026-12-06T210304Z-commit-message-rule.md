**Their words:**

also commit messages should make sense to someone who never saw our evals. say what session 2 or variant e is, or don't use them.

**What I did:**

- Added the rule to CLAUDE.md's Commits bullets, in its own line: a commit message makes sense to someone who never saw our evals, so say what an eval term means or leave it out.
- `./test` passed. Started the reviewer on the change. It is still running as I write this.
- Noted that the pushed unit 1 commit `d8c5c6d` uses "job 1 variant e", "session 2" and `recall_miss` without explaining them. It can't be changed, because history stays linear with no rewrites. The unpushed `73ea928` message uses no eval terms.

**Files changed:** CLAUDE.md.

**Where it stands:** not finished. I'm waiting for the reviewer, then I'll commit. Pushing `73ea928` and this commit waits for the person. The unit 2 plan still waits for their answers.
