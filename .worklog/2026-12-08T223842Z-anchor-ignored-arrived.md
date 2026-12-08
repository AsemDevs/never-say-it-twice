**Their words:** (none since the last entry)

**What I did:** The finishing session sent "anchor ignored folders": when looking for where an anchor moved, any folder git ignores, at any depth, is skipped, except the one holding the anchor's own file. It uses one local, read-only `git ls-files … --ignored` per search. Its review there found nothing open, with two notes. I checked the sha256. It isn't on the person's list, so I asked for their word. It may need --3way after batch 4's stale rename, which also changes expiry.py. The batch 4 reviewer is still running.

**Files changed:** none.

**Where it stands:** not finished: waiting for the batch 4 reviewer, and the person's word on anchor ignored folders.
