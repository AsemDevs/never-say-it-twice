**Their words:** (none since the last entry)

**What I did:** The batch 10 reviewer found nothing open in pre-check limits and confirmed every recorded limit against the code. Its notes: `git mv -n` is refused like `git rm -n`, and two lines still say dry runs aren't writes; how-it-works says a read is never refused; README line 92 reads as a promise that every unread write is told, though `install -d` isn't. I committed batch 10 as 44763fe (pre-commit `./test` passed) and pushed; CI is being watched in the background. I told the kept list session the sha for its one-line DECISIONS fix. Batch 11 is README tidy with the test comments: it applied with --3way and no conflicts across 26 files; README is 126 lines, `./test` passed and `./check` has no FAIL. One `reviewer` is on it, told to check the README guards line against the `install -d` limit.

**Files changed:** DECISIONS.md, solution/hooks/nsit/shellwrite.py, .worklog entries (in 44763fe). Batch 11 staged: README.md, DECISIONS.md, 25 test files (comments only).

**Where it stands:** not finished: batch 10's CI and the batch 11 reviewer.
