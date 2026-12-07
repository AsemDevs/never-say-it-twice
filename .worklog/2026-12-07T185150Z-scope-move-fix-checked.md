# Scope move: fix check clean; job 2 c runs started

**Their words:** none since the last entry.

**What I did:**
- **The fix-check agent reported the bug fixed, nothing open.** It probed the four named shapes and their close variants (braces, `**` in the middle, no literal prefix, a folder name that is a prefix of another) with a script in my scratch folder.
- **It left two notes:**
  - a move into a path with glob characters (a `[id]` route folder) leaves the scope unchanged, so if the old folder is gone the rule loads nowhere. That is no worse than writing the bracket path into `paths:`;
  - an old folder holding only symlinks or skipped folders counts as emptied, which only widens.
- **Started the job 2 c runs** on the final code, under the scenario's existing approval and the person's runs call: one control run, then one plugin run, on `claude-sonnet-5-5`. They are still running.

**Files changed:** none (this entry only).

**Where it stands:** waiting on the c runs. Then the patch and README, built once the other session lands job 2, rebased onto what lands.
