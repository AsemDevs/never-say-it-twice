**Their words:**

> new call on runs: while building, one control then one plugin run per variant. the full three and three set runs once at the end on final code, for all six jobs.

**What I did:**

- Before this message, the Stop hook asked for a `./test` run. I didn't run it in this checkout: my only change here is a work-log entry, and a run would stamp the slice 3 session's tree again. My code changes are in the scratch clone, where `./test` passed.
- Noted the new call on eval runs. It doesn't touch the scrubber patch, which has no runs. I didn't write it into DECISIONS or CLAUDE.md, because this checkout belongs to the slice 3 session. I'll pass it on word for word in the hand-over message, for that session to record.
- The review stand-in on the scrubber clone is still running; I have no result yet.

**Files changed:** this entry only.

**Where it stands:** waiting for the review stand-in.
