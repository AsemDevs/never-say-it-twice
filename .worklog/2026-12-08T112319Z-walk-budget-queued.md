**Their words:**

(none since the last entry)

**What I did:**

- The job 5 session sent walk-budget-and-spaces.patch (sha 9275a866…, on `70165b5`, 11 files); the checksum matches. By its account:
  - it drops the file walk's file-count cap, so its 5-second time budget is the only limit;
  - SessionStart shares one walk;
  - one log line is written when the budget runs out;
  - folder names with single spaces inside them are allowed in scopes and guards.
- That session's person's words for both changes reached me through the peer, so I'm asking the person to confirm before they go into DECISIONS. I queued the patch after shell-block, the handoff rewrite and spec boxes.

**Files changed:** none new. Uncommitted: shell-block (under review).

**Where it stands:** waiting for the shell-block reviewer, and for the person on the walk-budget calls.
