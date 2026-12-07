**Their words:** none since the last entry.

**What I did:**
- The reviewer on the spec revision reported 7 bugs and 10 nits:
  1. the replay line allowed a model call;
  2. the overrides list missed conflicts with DECISIONS;
  3. the scrubber-fixes section described the dropped backslash fix as if it had shipped;
  4. "why this order" contradicted the table, and job 3's new blocks had no "stops blocking" owner;
  5. job 3 e's pass line could never pass;
  6. extension 2 counted rules in a hook that never sees denied calls;
  7. a task rule's only loader was a cue word in the prompt.
- It also noted an uncommitted work-log entry from the other session, with a personal path in it.
- I fixed all 7 in `notes/spec.md`.
- I also fixed nit 14: the job 2 and 3 pass bars had claimed the person's approval, and they're now marked as mine, open to veto.
- The other nits are recorded in the unit report, not fixed.
- `./test` passed. I started a fresh reviewer on the fixes only. It is still running, and I haven't seen its result.

**Files changed:** notes/spec.md

**Where it stands:** not finished: waiting for the fix check, then the commit, then a push on their approval.
