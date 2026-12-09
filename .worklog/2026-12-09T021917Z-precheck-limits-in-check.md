**Their words:** "pre-check limits"

**What I did:**
- In a fresh scratch clone on main (64f9ecb), I wrote a docs-only change.
- DECISIONS now records slice 3's four landing-review notes as known limits:
  - a wrapper after `xargs` isn't dropped;
  - a path in another letter case passes on a Mac;
  - a one-path `install -d` passes;
  - `git rm -n` is refused.
- I corrected the two DECISIONS sentences that overstated the check: wrappers are dropped "except after `xargs`", and paths are matched in exact letter case. I made the same correction to the wrapper sentence in `shellwrite.py`'s docstring.
- `./test` passed apart from the clone's hooks check, and `./check` had no FAIL.
- A general-purpose checker, briefed with reviewer.md, is checking each limit against the code. It is still running.

**Files changed:** this entry. In the scratch clone: DECISIONS.md and `solution/hooks/nsit/shellwrite.py` (docstring only).

**Where it stands:** not finished. Waiting on the check, then the patch goes to slice 3.
