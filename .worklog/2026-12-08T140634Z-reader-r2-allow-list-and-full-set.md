# Reader round 2 (allow-list) under review; full set running on main

**Their words:**
- "reader round 2 allow-list. send reviewer line. last round: if its review finds anything, park the reader and go to the python check"
- "code freeze at 20:00, the reader round ends by 19:30 either way. yes run the full set now from a fresh clone of main, in the background. an invalid run gets rerun, up to six runs per variant"

**What I did:**
- **Sent the approved reviewer.md line to the slice 3 session,** as a merge into the existing shell clause. Slice 3 replied that it will land it as its own docs(reviewer) commit after its guard forms unit.
- **Rebuilt the reader's front end as an allow-list:**
  - a hand scanner takes a call apart only when every piece is on a short list: plain words, simple quotes, `NAME=` with one value and nothing glued after, `;`, `|`, `&&`, `2>&1`, and redirects after a space;
  - a `$(…)` may hold only read-only stages;
  - any other call is read exactly as on main;
  - a comment ends the call;
  - `find -exec`-style words read as nothing;
  - the "keep chained" limit is never newly reached.
- **Tests:**
  - added regression tests for every case the fix check left open;
  - the clone's `./test` passed;
  - the replay of every recorded shell call shows 0 violations, and only the same 9 worked runs changed reading.
- **Cut the patch against main** (sha256 3e22cb3a…ade9, in the shared trials folder). It applies to main at 893e5bc, and the unit tests pass there (1141 tests).
  - In that fresh clone, `./test` stops on its git-hooks setup check. Setting the hooks path there was denied twice, so I didn't work around it.
- **Started a fresh general agent** to review round 2 in that clone, on the reviewer rules.
- **Full set:**
  - wrote a driver that runs 3 Sonnet plugin runs per variant (6 for job 3 scope c and d) and reruns an invalid run up to 6 runs per variant, then one Haiku smoke run per variant;
  - started it on a clone at 72e128b. Guard forms landed as 893e5bc a minute later, so I stopped it after about 5 minutes, checked that no run processes were left, and restarted it on a fresh clone at 893e5bc.

**Files changed:** this entry. Outside the repo: scratch clones, the driver script, the patch file.

**Where it stands:** the reader review is running; if it finds anything, the reader is parked and I go to the Python check. The full set is running in the background.
