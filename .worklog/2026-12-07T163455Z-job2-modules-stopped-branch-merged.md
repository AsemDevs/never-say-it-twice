# Job 2's two modules: fix check done, stopped on branch-merged after two rounds

**Their words:** none since the last entry.

**What I did:**
- The fix-check stand-in reported 3 bugs, 1 bypass and 1 unconfirmed note, each reproduced with a probe:
  - **Bug 1:** `branch-merged` still retires wrongly when a branch with no commits of its own sits on main and another branch merges main in. This is the second failed round on the same problem.
  - **Bugs 2 and 3:** a git-ignored bare name (`CLAUDE.local.md`) is still flagged as stale, and so is an ignored path once the time limit has passed.
  - **Bypass:** an anchor written as `.ENV` read the real `.env` on a case-insensitive file system.
  - **Note (unconfirmed):** a deeply nested `package.json` might raise a recursion error on Python 3.8.
- Fixed the bypass test first: secret file names are now matched in any case for anchors. The new test failed three times before the fix and passes after it.
- The same case gap is in `scrub.is_secret_file` itself, which the store uses for anchors. That code was there before this patch and isn't in it.
- Bugs 2 and 3 and the note neither leak a secret nor break a job, so they go into the README as known limits, per the rule.
- Stopped on bug 1 under the two-rounds rule, and asked the person which fix to take.
- `./test` in the clone passed all seven checks.

**Files changed:** none in the repo (this entry only). In the scratch folder's job 2 clone: `solution/hooks/nsit/expiry.py` and `tests/test_plugin_expiry.py`.

**Where it stands:** blocked. I'm waiting for the person's call on `branch-merged`. Then come the patch, the README and the fresh-clone proof.
