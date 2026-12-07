**Their words:**

(none since the last entry; the fix check reported)

**What I did:**

- The fix-check agent I started checked the pointer fix's second round, read-only. It said it changed nothing in the clone and ran its repros as scripts in my scratch folder. It reported the fix closed for every path it could reach and no new bug. It noted one latent case today's code can't reach: running the pointer removal twice on one rule would cut a matching tail from its `until` text.
- **The rebuild:** main was at `3cdb8ba`, the source-name unit. In a fresh scratch clone there, the fixed patch applied cleanly.
  - Rule source lines now name the person, and job 5's reader of the person's quoted words only knew "(you, date)", so a check guard couldn't use them.
  - I wrote a test (it failed), then widened the pattern to any name; the test passes.
  - Nothing else in job 5 expects "(you, …)".
- **Checks:** `./test` passed, and `./check` gave no FAIL; its one WARN is about older work-log entries already on main.
- **The proof:** I wrote the patch to the trials folder's `job5-clean` folder. A fresh GitHub clone at `3cdb8ba` took it cleanly, and `./setup` and `./test` passed all seven checks.
- **The README there:** updated with the base, sha, proof, the four findings and their rounds, the source-name change, the two known limits, and that no eval ran on this patch.
- **The hand-over:** I sent slice 3 the message. The patch doesn't touch `expiry`, where branch-merged lands next.

**Files changed:** none in this checkout except this entry (the patch and README are in the trials folder).

**Where it stands:** done; handed over to slice 3, which lands it. Nothing else is queued for me.
