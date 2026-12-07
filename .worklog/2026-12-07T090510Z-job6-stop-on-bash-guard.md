# Job 6: fix check: Bash under path guards failed twice, stopped and reported

**Their words:** none since the last entry.

**What I did:**
- The fix-check reviewer reported, found by reading; its guard blocked reproducing.
  - **Fixes 1 and 2 are closed:** a command is now scrubbed before the log cuts it, and folder-form guards are read as `<path>/**`.
  - **Fix 3, path guards covering Bash, is still open:**
    - A bypass: the command is split on `|`, `;` and `&` before quotes are read, so `sed -i 's|a|b|' shop/platform/http.py` and `sed -i 's/x/&y/' …` get through.
    - A bug: a quoted word ending in `>` (`grep -n "Promise<void>" shop/platform/api.ts`, `grep "=>"`) makes the next word a redirect target, so ordinary greps are denied. That also spends a fresh `nsit allow` grant on them.
    - A likely bypass: a target above the guarded folder, or none at all, isn't caught (`git checkout -- .`, `rm -rf shop`, `git stash`).
  - It also listed five nits.
- This is the second failed round on the same problem (the first review found the Bash bypass; my fix brought these). CLAUDE.md says to stop and report, so I didn't fix again and committed nothing.
- I wrote out the person's options, with my recommendation, in the reply.

**Files changed:** none since the last entry.

**Where it stands:** blocked, waiting for the person's call on fix 3.
- The tree holds units 1 and 2 with fixes 1 to 3, uncommitted. `./test` passes on it.
- The goal ("committed locally with a clean review") isn't met.
