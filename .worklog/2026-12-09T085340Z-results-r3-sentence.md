**Their words:**
in the results patch, one plain sentence: final set on 6f7dbd6, rerun on ce6fece with the job 4 fixes, anything after that is unit tested only

(Before that, a Stop hook asked for ./test; I said why I'm not running it in this checkout: only a work-log entry changed here, and the patch was tested in a clone.)

**What I did:**
- Added one sentence to the end of the README rerun bullet in the results clone: "The final set ran on `6f7dbd6` and again on `ce6fece`, with job 4's fixes for failure a and b; anything that landed after that is unit tested only." I named failure a and b, since only those two ran with the job 4 fixes.
- Wrote rerun-results-r3-on-5c4d92b.patch. It applies to main; the README is 126 lines.
- Sent it to slice 3 with its sha256 as the replacement for r2.

**Files changed:** none here except this entry; the patch in the shared trials folder.

**Where it stands:** r3 is with slice 3 for the person's last batch.
