# Audit session's pipe finding passed to unit 6

**Their words:** none. The audit session sent a finding: in its long run on a776962, `npm run test:unit 2>&1 | tail -30` printed "Missing script" with exit 0, then `npm test 2>&1 | tail -30` passed, and no lesson was kept. Its evidence is in the shared trials folder under longrun/results (s04, s04b).

**What I did:**
- I passed the evidence to unit 6's fork as the fixture shape. I asked it to read the working side through the pipe too (`npm test`, not the pipe).
- I asked it to report whether s04b would keep a lesson after the fix, since Sonnet wrote no tag there ("no tag in a nominated turn and none tried"). It is not to build an ask for a tag, which the person parked earlier.
- I replied to the audit session that this is unit 6, being built.

**Files changed:** this entry.

**Where it stands:**
- unit 6: building;
- unit 3: fix check running;
- unit 5: review running;
- units 1, 2 and 4: with slice 3.
