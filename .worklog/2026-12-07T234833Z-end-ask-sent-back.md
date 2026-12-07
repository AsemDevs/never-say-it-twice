**Their words:**

(none since the last entry)

**What I did:**

- My reviewer on the end-ask patch found 3 bugs, by reading:
  1. The `replace` answer is refused for a guarded rule kept this same turn, and after the block that refusal is only logged.
  2. A pending proposal re-raised by the replace blocks a second time after a block.
  3. A dropped anchor (secrets file, inexact text) gets no ask, because the check reads the tag, not what was kept.
- Its notes:
  1. The ask's example always shows `scope=`.
  2. `_LASTS` matches "once" and "while" in ordinary sentences.
- As with job 5's first review, I sent the three bugs and the notes back to the job 5 session for a fixed patch, and stashed the patch here.
- Recorded the person's call declining the scope c and d asks in DECISIONS, and updated the spec's Finishing items: the full set again, and the anchor ask sent back. `./test` passed and `./check` has no FAIL. I started a reviewer on this docs diff; it is still running.
- The finishing session handed over a tag-parser patch for Haiku's two malformed tag shapes (sha cdc13551…, on `58e72d8`). It lands after this docs unit.

**Files changed:** uncommitted: `DECISIONS.md`, `notes/spec.md`. Stashed: the end-ask patch.

**Where it stands:** waiting for the docs reviewer; then the tag-parser patch; the end-ask patch comes back fixed later.
