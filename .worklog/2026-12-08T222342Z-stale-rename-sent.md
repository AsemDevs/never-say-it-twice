**Their words:**

(none since the last entry)

**What I did:**

- The round-2 fix check reported nothing open. Its reports:
  - both fixes close their inputs;
  - each new test fails with its fix turned off, checked in a scratch copy in the shared trials folder;
  - the inside-the-folder skip can only make the whole-folder check fail, never pass.
- It left two notes:
  - a file name holding a double quote, a backslash, a tab or a newline is still quoted by `ls-tree`, so a folder with one can be taken for a whole move (`-z` would close it);
  - a folder renamed in the same commit as a file inside it names nothing (a safe miss).
- Two fix rounds are used, so both notes stay as known limits for a later unit.
- Checked that main is still 1a92846 and that the patch applies cleanly to a fresh checkout.
- Sent `stale-rename-on-1a92846.patch` (sha256 b9956a29…) to slice 3, with the person's words, the proof, the review history and both notes.

**Files changed:** this entry. In the shared trials folder: an apply-check clone.

**Where it stands:** sent to slice 3 for landing. Next is the handover the person mentioned.
