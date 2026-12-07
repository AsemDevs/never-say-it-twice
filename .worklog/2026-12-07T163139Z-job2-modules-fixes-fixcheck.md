# Job 2's two modules: review findings fixed, fix check running

**Their words:** none since the last entry.

**What I did:**
- The reviewer stand-in reported 4 bugs, 1 bypass and 3 notes, each reproduced with a probe.
  - **Bugs:**
    - stacked branches and branches with no commits of their own read as merged;
    - `branch-gone:origin/x` read as gone while the remote branch existed;
    - dotted code names such as `threading.Lock` and `response.json` were flagged as stale `CLAUDE.md` paths;
    - build output, install output and `npm run`/`make` with options were flagged on correct lines;
    - (this one is the fourth bug's second half, listed here for clarity) an unreadable file raised an exception.
  - **Bypass:** an anchor on a secret file read that file.
  - **Notes:** unflattened text in returned reasons; a bare-path anchor "moving" to an unrelated file of the same name; no shared time limit for git.
- I wrote a test for each finding first. All failed for the reported reasons, except two pins that already held: the fast-forward limit and a bare doc name. Then I fixed all of them, notes included:
  - a branch counts as merged only through a merge commit; fast-forward merges now read as not merged, a known limit pinned in a test;
  - remote-qualified branch names are matched;
  - extensions are matched case-sensitively, and bare names count only with a doc or config extension;
  - built and installed folders and git-ignored paths stay silent, and so do `npm run`/`make` with any option;
  - unreadable files stay silent;
  - a secret file is never read for an anchor;
  - paths that would change when flattened are refused;
  - a bare-path anchor moves only when it has exactly one namesake;
  - one deadline bounds all git calls.
- Two existing tests broke after the fixes:
  - one was a real regression, my drop of the redacted-literal check, which I restored;
  - the other used `tools/build`, now inside the built-folder skip, so I renamed it to `tools/deploy`.
- `./test` in the clone passed all seven checks.
- Started one fix-check stand-in on these fixes only. I'm making no edits while it runs.

**Files changed:** none in the repo (this entry only). In the scratch folder's job 2 clone: `solution/hooks/nsit/expiry.py`, `solution/hooks/nsit/handwritten.py`, `tests/test_plugin_expiry.py`, `tests/test_plugin_handwritten.py`.

**Where it stands:** not finished. I'm waiting for the fix check. Anything it finds that neither leaks a secret nor breaks a job goes into the README as a known limit. Then come the patch, the README and the fresh-clone proof.
