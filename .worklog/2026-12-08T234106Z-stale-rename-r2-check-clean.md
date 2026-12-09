**Their words:** none since the last entry.

**What I did:**
- The stale-rename round-2 fix check (a helper agent) reported nothing open and two notes. It said it reproduced:
  - that the new test fails with the fix removed;
  - that a proof the clone holds goes from "met" to "ask", never to "not met", so job 2 isn't broken.
- I recorded both notes as known limits in DECISIONS:
  - in a partial clone such a rule asks instead of ending by itself, on any git version;
  - a timed-out partial-clone check asks rather than reading "can't be checked".
- I also fixed my wording in DECISIONS and in a code comment: "as git 2.44+ answers" holds only for a proof the clone lacks. These changes are docs and a comment only.
- A full `./test` run in the clone began just before the comment edit. I'll run it once more on the final tree before sending.
- Patch two's round-2 fix check is still running.

**Files changed:** this entry. In the shared trials folder: `DECISIONS.md` and `expiry.py` (a comment) in `stale-rename-r4`.

**Where it stands:** not finished: a final `./test` for stale rename, and patch two's fix check. Then both go to slice 3.
