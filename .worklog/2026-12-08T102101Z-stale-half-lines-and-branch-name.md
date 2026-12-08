**Their words:**

next unit, two small things from a real project. one: CLAUDE.md had a line with two facts, a config path that is still right and a docs folder that had been moved. the proposal removed the whole line, so the true half went too, and it did not notice the folder was only moved. keep what is still true. two: the message for an ended rule says merged into main on a repo whose branch is master, say the real branch

**What I did:**

- **The base:** a fresh scratch clone of main at 85bc9ae.
- **Tests first:** five new tests, failing before the code.
- **Fix one:**
  - a stale line is proposed for removal only when every code span on it is stale;
  - a moved file whose name is common is found by the folders at the end of its path, so a moved docs folder becomes a "replace the path" proposal;
  - the session-start note now says not to rely on "that part of the line". That changed four pinned strings in an existing test.
- **Fix two:** the merge check keeps the names of the main branches it compares with. An ended rule now says the branch that holds the work ("merged into master"), and the "can't tell" ask lists the names.
- **Docs:** two lines added to DECISIONS.
- **Checks:** ./test in the clone passes except the hooks-path check.
- **The patch:** stale-half-lines.patch (sha256 86f3b51e…), sent to slice 3 to hold until eval results arrive.
- **Not run yet:** job 2 stale-claude-md d and job 2 expiry e, which touch this code. They need the person's yes.

**Files changed:** none in this checkout except this entry. The patch is in the trials folder.

**Where it stands:** waiting on the person's yes for the two eval runs.
