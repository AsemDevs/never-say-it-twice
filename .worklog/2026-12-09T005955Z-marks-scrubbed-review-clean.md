**Their words:** none since the last entry.

**What I did:**
- The stand-in review of patch 3 (marks scrubbed only when the scrubber changes the prompt) found nothing open. The full suite passed in the clone. The fixture needs no change.
- It left two notes. First, the unchanged-prompt test can't tell raw from scrubbed text; the fixture bar is the real guard. Second, the DECISIONS cost line was narrower than what now takes the scrubbed path: a URL's plain user, a 40-hex sha, and kept commands holding a cut part, which now match.
- I widened the cost line in the clone (docs only) and committed it there.
- Batch 7 isn't pushed yet (origin is still 0d4d958).

**Files changed:** DECISIONS.md in the clone; this entry.

**Where it stands:** waiting for batch 7's sha. Then I apply all three patches on it, check them, and send them to slice 3 for batch 8.
