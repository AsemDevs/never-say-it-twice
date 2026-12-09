**Their words:** (none since the last entry)

**What I did:** The cleanup session stopped README tidy under the two-rounds rule. Its r4 fix check found the post-call check never sees an empty folder, however it's made (`sh -c 'mkdir …'`, a relative path after `cd`, other letter case on a Mac). So the guards wording still overclaims. It has put a wording to the person, and asked me not to land r3 or r4. I won't. Batch 11's `check` run passed; `ci` is still running, watched in the background.

**Files changed:** none.

**Where it stands:** waiting for the person: the commit gate call, and the README tidy wording, now with them.
