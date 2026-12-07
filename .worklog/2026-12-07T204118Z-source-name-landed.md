**Their words:**

(none since the last entry)

**What I did:**

- The source-name reviewer reported nothing open and recorded its verdict. Its notes:
  1. `_who` takes out quotes, parentheses and colons after the scrub, so a deliberately odd git user name can rebuild an HTML comment marker, or a `.env` value the scrubber missed because a "(" split it.
  2. Two tests assume the temp folder isn't inside a git repo.
  3. A long name can end in a cut "[redac".
- I committed it as `3cdb8ba` (`./test` and `git commit` exit 0) and pushed. CI's `ci` (47913878790) and `check` (47913878664) both succeeded.
- I told the job 4 session to rebase branch-merged onto `3cdb8ba`, since it now lands before job 5. I told the job 5 session where main is, and not to include my two stashed doc lines.

**Files changed:** `3cdb8ba` (the source-name unit: `expiry.py`, `store.py`, `main.py`, three test files, `DECISIONS.md`, `README.md`, `notes/spec.md`).

**Where it stands:** done. Waiting for the branch-merged and job 5 patches, and for the person on note 1, the runs call and the CLAUDE.md Haiku line.
