# Wide-scope ask: fix round 1 after slice 3's review

**Their words:** none since the last entry. This entry follows a message from the slice 3 session, not from the person.

**What I did:**
- **Slice 3's review of the wide-scope ask found 5 bugs and 3 notes,** and set the patch aside. In its words:
  - a fixed folder deeper than one level never fired;
  - a glob with more after its wildcard was offered as a whole folder;
  - the answer would drop a rule's end, since a replace takes its end only from the new tag;
  - the end ask and this ask could ask for two replaces of one rule in one block;
  - a guarded rule kept its wide guard.
  - Notes: raw paths kept in the data folder, a full list read as complete, and several globs collapsed to one.
- **Rebuilt the patch on current main in a fresh scratch clone.** I wrote a regression test for each finding first; they failed, then `./test` passed.
  - **What the fix does:**
    - every folder in the base is checked;
    - only a whole-folder glob brings the ask;
    - the ask goes out only for a plain folder rule: one glob, no end, anchor, task, moment, guard or replace, not a lesson, and not when the end ask goes out for the same rule;
    - a path the scrubber would change is never kept, and a stand-in mark stops the ask, as it does once the list is full.
  - The seven too-wide rules from the final set still get the ask.
- **Left the approved wording unchanged.** One clause, about the task attribute, now never applies; I told slice 3.
- **Sent the fixed patch back to slice 3** for its check of the fixes.

**Files changed:** this entry. Outside the repo: the fixed patch in the shared trials folder.

**Where it stands:** fix round 1 is with slice 3 for its check.
