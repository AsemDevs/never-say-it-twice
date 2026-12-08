# Known limit tmpdir in, python check v3 sent; hand-over

**Their words:** "known limit tmpdir. scope c d stay unmarked. no readme results now, the final set at the freeze replaces them"

**What I did:**
- **The tmpdir known limit:** I added the person's call to the Python check patch, in docs only: a README Known limits bullet and a sentence in DECISIONS §17. On Linux, a missing or unwritable TMPDIR makes the plugin step aside, saying python3 failed.
- **Main moved to 3cfe8ce,** whose README change conflicted with my patch, so I moved the clone up to it and reapplied the unit.
- **Slice 3's heads-up:** it said the hang test's 20 s bound sits below reviewer.md's ~7× rule. I raised it to 45 s (about 7× the ~6 s it takes).
- **`./test` passed** in the clone on 3cfe8ce.
- **Sent v3 to slice 3** (sha256 566f45eb…9473). It replaces v1, applies to main at 3cfe8ce, and its code is unchanged since the fix check found nothing open.
- **Slice 3 said** the person's order puts the python check last, after plain line, guard case and a possible reminder unit, and that the freeze is 17:00 UTC.
- **The person's two other calls:**
  - scope c and d stay unmarked;
  - no README results: the final set at the freeze replaces them.

**Hand-over (where things stand):**
- **Reader widening:** parked after its round 2 review. The parked diff is in my scratch folder. On main, already there before this unit, `ls && TOKEN='my secret' make test` keeps part of the quoted value.
- **Python check:** v3 is queued last with slice 3. Its landing review runs on main at that time.
- **Full set on 893e5bc:**
  - reported to the person;
  - fails: job 2 expiry e (1/3), job 3 scope b (0/3), job 4 secret c (parked);
  - scope c 6/6 and d 1/6, unmarked.
- **Open next step:** slice 3 lands python check v3 and reports CI.

**Files changed:** this entry. Outside the repo: the scratch clone and patch v3.

**Where it stands:** stopped, as the person asked. Waiting on slice 3's landing of the Python check.
