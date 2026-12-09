**Their words:** (none since the last entry)

**What I did:** The finishing session sent a docs-only patch, "pre-check limits". It records batch 8's four pre-check notes as known limits in DECISIONS, and corrects the claims that overstated the check, in DECISIONS and the shellwrite.py docstring. No code changes. Its review there found 1 bug: `install -d` isn't told at all until a file is written there. Fixed in one round. I checked the sha256. The person's call was given in that session, so I asked for their word here.

**Files changed:** none.

**Where it stands:** waiting for the person's word on pre-check limits.
