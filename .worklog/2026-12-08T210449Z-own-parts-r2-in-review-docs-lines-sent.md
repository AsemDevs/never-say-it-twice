**Their words:**

yes own-parts round 2. yes docs patch now

**What I did:**

- Own-parts round 2, in the scratch clone `own4` (main `feea8d8` plus round 1):
  - Tests first. I added one test covering the two bypasses, the cap note, and stream redirects that must stay quiet (`>&2`, `2>&1-`, `1>&-`, `2>&1;ls`). I watched it fail.
  - Fixes in ownfiles.py:
    - Brace ranges of single characters are expanded by code point, as bash and zsh do, before the word is lower-cased.
    - Past 64 expansions, a word counts as naming the folders.
    - After `>&`, only a stream number, `-`, or both, followed by a word end, is a stream; anything else is a file.
  - I updated the docstrings and the DECISIONS entry to match.
  - `./test` in the clone passes 6 of 7 ("git hooks are on" can't pass in a clone). The own-files tests also pass on Python 3.9.6.
- I started a fresh general-purpose agent, briefed with `reviewer.md`, to fix-check round 2 only. It's still running; I don't have its result.
- The docs patch, built in a separate clone (`docs1`) so the reviewed tree wasn't touched:
  - I merged the reviewer line into reviewer.md's existing sentence about checking every path that reaches an outcome.
  - I added the digest note to the README's secrets limit line.
  - `./test` there passes 6 of 7. The patch applies to `feea8d8` and to the live checkout.
  - I wrote it to the shared trials folder as docs-lines/docs-lines-on-feea8d8.patch (sha256 e2cdafe1…aaeaa) and sent it by message to the slice 3 session. The message is in that session's inbox; I don't know yet whether it has read it.

**Files changed:** this entry. Outside the repo: the two scratch clones and the docs patch in the shared trials folder.

**Where it stands:** own-parts round 2 is waiting on its fix check. This is the last round I may run: if the check finds anything open, I stop and report. The docs patch is with slice 3 to land.
