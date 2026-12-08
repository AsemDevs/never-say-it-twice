**Their words:**

(none since the last entry)

**What I did:**

- The round-1 fix check said all three round-1 bugs are closed, and that every new test fails with its fix turned off. It found one new bug: the whole-folder check's `git ls-tree` printed non-ASCII paths quoted, so `lib/café/` looked empty and the one-file-out case came back. It also noted that a file renamed inside the folder made the lookup give up. It said it redid its scratch work in the shared trials folder after the person's rule, and removed it.
- Fix round 2, the last allowed, tests first (both new tests failed before):
  - `ls-tree` now reads paths unquoted, as the log does;
  - a rename inside the folder is skipped, so a renamed post doesn't hide the folder's rename.
  
  I added one DECISIONS line. `./test`: all seven checks passed.
- Main moved to 1a92846 (another landing batch). I three-way applied the patch in a fresh clone with no conflicts; `./test` passed there.
- Wrote `stale-rename-on-1a92846.patch` (sha256 b9956a29…) and started a fresh stand-in to check round 2, briefed to keep all scratch work in the shared trials folder.

**Files changed:** this entry. In the shared trials folder: the new clone, the patches and the review clone.

**Where it stands:** waiting for the round-2 fix check. If it finds another bug, I stop and report (two rounds used).
