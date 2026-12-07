# Reader widening: option 1 built test-first; final check running

**Their words:**
> option 1. then the three haiku runs and hand it to slice 3. hold the full set until the anchor ask and your reader are both on main, slice 3 will tell you, then run it once the same way as tonight

**What I did:**
- **Built option 1 test-first in the scratch clone.** After read-only looks joined by `&&`, only a 0 now counts. Any non-zero result there teaches nothing: a failed call, a non-zero `$?` or `${PIPESTATUS[0]}` echo, or a failure line kept by `tail`. The output-based check the review and fix check had found holes in is gone.
- **Tests:** I pinned the fix check's four inputs and four more forms as nothing, and changed two shape-table rows that had read a failure after looks. Eight new cases failed first, then passed.
- `./test` in the clone: all seven checks pass.
- **Fed Haiku's real commands from the four job 4 b runs to the reader again.** Every run still reads at least one `make test` failure and one success of the other test command. Only the `cat … && make test; echo` call now reads as nothing, as intended.
- **Started a narrow final check** with a fresh general-purpose agent, as offered with option 1.
- **Told the scrubber-cases session** that C is theirs, after it reported its person had settled it.
- **Told slice 3** the person's call: hold the full set until the anchor ask and the reader are both on main, then run it once the same way as tonight.

**Files changed:** this entry. In the scratch clone: `lessons.py` and `test_plugin_lessons.py`.

**Where it stands:** waiting on the final check. Then the three Haiku runs and the hand-over to slice 3.
