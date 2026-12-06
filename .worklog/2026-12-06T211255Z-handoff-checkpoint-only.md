**Their words:**

leave notes/handoff.md to /checkpoint only. it's a snapshot at the time and sha in its header, so being behind isn't a bug. add that to reviewer.md.

**What I did:**

- A reviewer is still running on the current change. Edits wait while a review runs, and stopping a reviewer leaves a mark that blocks stamps until a new session. So I haven't changed anything yet.
- Planned, for once the reviewer reports:
  - put `notes/handoff.md` back to its committed version, undoing my Next-step edit;
  - add the line to `reviewer.md`;
  - add "only /checkpoint writes it" to CLAUDE.md's handoff sentence;
  - then run `./test` and the reviewer again.

**Files changed:** none (this entry only).

**Where it stands:** waiting for the running reviewer to finish.
