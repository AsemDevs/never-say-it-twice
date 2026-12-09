**Their words:** none since the last entry.

**What I did:**
- The stand-in reviewer on the correction note found nothing open. It left three notes:
  - "the tag below" sits before the tag form, not above it;
  - "never-say-it-twice:" now appears twice in a row;
  - the docstring's "3 of 12", which matches the ce6fece rerun's three no-tag fails.
  I changed nothing, so the runs tested the unit as built.
- All 34 runs were valid. I graded them:
  - job 4's lesson-folder patch: failure a 3/3 and failure b 3/3;
  - the correction note: scope c's first 3 went fail, pass, fail (1/3), and 4/6 over all. Both first-3 fails logged "no tag in a nominated turn and none tried; not asked", the same cause as before;
  - job 2 expiry c and e each failed their one run on behaviour (session 3 and session 2);
  - the other 19 single runs passed, among them job 4 failure a and b.
- The correction note misses the person's bar: scope c under 2 of its first 3, and two other variants failed. So it doesn't land. Under the person's rule we keep 22 of 23, with scope c as is, which is what main already shows at 6ec3fab.
- Copied the 34 run folders into evals/results/ (git-ignored).
- Told the job 4 session and slice 3.

**Files changed:** 34 run folders in evals/results/ (git-ignored), and this entry.

**Where it stands:**
- The correction note is dropped and not sent; the clone keeps it.
- The lesson-folder patch has passing reruns, and slice 3 lands it.
