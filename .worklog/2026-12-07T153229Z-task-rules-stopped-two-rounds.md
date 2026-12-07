**Their words:** none since the last entry (the fix check reported).

**What I did:**

- The fix check found a bypass (§15), by reading: `cues()` scrubs each cue as written and in upper case, but stores the lower-case form, which is never scrubbed. A token that's really lower case, written in upper case (a Databricks `DAPI…-1`, which the scrubber matches only in lower case), passes both checks and is stored as the real token. The verdict wasn't recorded.
- That is the second failed round on the cue-scrub problem, so under the two-round rule I stopped and reported, with no third attempt. The task-rules unit is uncommitted; `./test` passes on it.
- My proposed fix, for the person to approve: scrub the stored (lower-case) form as well as the written and upper-case forms, and cap each word of a cue at 20 characters, since a real cue word is never a long token. Tests for both directions (upper to lower, lower to upper), and a check that nothing reaches disk.

**Files changed:** none since the last entry.

**Where it stands:** blocked: the person's call on the fix, then a fix check, commit, push; the person also wants to checkpoint and clear the session.
