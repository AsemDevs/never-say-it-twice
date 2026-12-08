# Full set on 6f7dbd6: report

**Their words:** none since the last entry.

**What I did:**
- **The full set finished** on a fresh clone of 6f7dbd6, with Sonnet plugin runs and invalid runs rerun up to 6 per variant.
- **I read each failed run's transcript** with my scratch scripts.

**Results:**
- **3 of 3:**
  - job 1 a, b, c, e;
  - job 2 expiry a, b, c, e; stale d;
  - job 3 moment e; scope a and b;
  - job 4 network d;
  - job 5 a, b, c;
  - job 6 a, b, c.
- **Job 3 scope d:** 6 of 6.
- **Job 3 scope c:** 3 of 6. In runs 3, 5 and 6, session 1 wrote no tag at all after the correction (which holds a fake token). The Stop hook doesn't ask again after a reply with no tag (a known limit), so no rule was kept. In the full set on 893e5bc this variant was 6 of 6.
- **Job 4 a and b:** 2 of 3 each. In a run 3 and b run 1, session 1's working call was `make test PYTHON=python3 2>&1 | tail -5; python3 tools/run_tests.py 2>&1 | tail -N`, a chained shape the reader reads as nothing. No lesson was kept, and session 2 ran `make test` first.
- **Job 4 secret c:** 2 of 2 valid, from 6 runs. 4 runs were invalid: the permission list refused the env-load call.
- **Job 1 new-file f:** evidence only, 1 valid of 6.
- **Haiku smoke, apart:**
  - would fail: job 2 expiry a, b, c, e and scope b;
  - invalid: stale d and new-file f;
  - the rest would pass.
- **Expiry e and a both passed,** so the single-file ask stays held, per the person's call.

**Files changed:** this entry. Outside the repo: the run output folder.

**Where it stands:** reported to the person, who decides what else lands.
