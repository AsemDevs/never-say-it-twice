**Their words:**

reworded. yes MIT. tell me when to run checkpoint so it doesn't disturb the review.

**What I did:**
- I checked the two work-log entries against `./check`'s secret pattern. The 6 Dec entry no longer matches. The 7 Dec 06:43 entry still holds the URL-with-password shape on its line 7.
- I told them to run `/checkpoint` only after Basics is committed and pushed: a checkpoint commit changes `notes/handoff.md` and HEAD while the reviewer holds the tree, so its stamp would fail.
- MIT waits for the review to finish: the LICENSE file and the manifest's `license` field change files the reviewer holds. They go in with the next round or a small follow-up unit, reviewed on their own.
- The Basics reviewer is still running. I haven't seen its result.

**Files changed:** none

**Where it stands:** waiting for the Basics reviewer, and for them to reword the one remaining entry.
