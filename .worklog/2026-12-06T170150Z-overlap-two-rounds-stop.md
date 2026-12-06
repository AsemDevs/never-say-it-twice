# Reviewed-tree check: overlap fix failed twice, stopped

**Their words:**

> read the handoff. fix the 5 findings with tests, fresh reviewer, commit when it stamps, then ask me to push.
> my answers, record them after the check lands, own commit:
> 1. guarded rules block on the first break. a guard only exists when i named a command or path, and once an edit happened it's damage, not a reminder. nsit allow covers false positives, the deny reason should say so. update §12 and say what it replaces
> 2. drop the generator, fine, the control has to fail
> both claude.md lines ok

**What I did:**

- I read the handoff and ran `./test` (passed).
- I fixed the five open findings in `review_marker.py`:
  - a review that doesn't stamp now removes the stamp;
  - stop runs its git call before it deletes anything, and a failure becomes the outcome;
  - an overlap check (first a shared flag file);
  - the expiry check in the broken-mark test;
  - the verdict command added to reviewer.md's allowed list.
- I added tests and recorded in DECISIONS that agent definitions load at session start.
- Reviewer round 1 (a fresh agent) said the five fixes were in, then found 1 bug and 2 nits:
  - the bug: a stuck mark from an interrupted reviewer kept the shared overlap flag alive, which refused more reviews than it should;
  - the nits: the guard's wording, and `verdict()` opening its file before the git call.
- I moved the overlap flag into each mark, fixed both nits, added a stuck-mark test, and `./test` passed.
- Reviewer round 2 (a fresh agent) found 1 bypass and 2 nits:
  - the bypass: two reviewers started at the same moment can both miss the overlap check (no lock between the list and the write), and a live review that runs past 30 minutes drops out too;
  - nit: `now` means both a tree id and a clock time;
  - nit: the fingerprint.py tidying (`stamp_path(root, kind)`, `recorded()`, the rename to `WORKLOG`) belongs in its own `refactor:` commit.
- That makes two failed rounds on the overlap problem, so I stopped and reported, per the working rules. Nothing is committed. I didn't record the person's answers yet: they wait for the check to land.

**Files changed:** .claude/hooks/review_marker.py, .claude/hooks/reviewer_bash_guard.py, .claude/agents/reviewer.md, tests/test_dev_hooks.py, DECISIONS.md (plus the uncommitted reviewed-tree check from the last session).

**Where it stands:** blocked, waiting for the person to choose how to handle the overlap race and whether to split the refactor commit.
