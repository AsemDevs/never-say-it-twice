**Their words:** none since the last entry.

**What I did:**
- The fix-check agent passed the two test comment fixes and found one bug in the README headline: job 4 c's early control runs were invalid, so they didn't repeat the mistake, and the headline didn't allow for that.
- I changed the headline to say "every valid control run".
- I wrote a round 3 patch to the shared trials folder (readme-tidy) and checked that it applies to main.
- I started a fresh fix-check agent on that one line; its result isn't in yet.
- This is the second fix round on the headline. If this check fails too, I stop and report, under the two-rounds rule.

**Files changed:** none here except this entry; in the clone, README.md line 9.

**Where it stands:** in the fix check.
