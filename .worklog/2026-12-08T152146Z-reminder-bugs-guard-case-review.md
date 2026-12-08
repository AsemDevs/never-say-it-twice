# Reminder unit back with 2 bugs; guard case in review; new order

**Their words:** "keep landing past 20:00. order: guard case, scope b, reminder when its fix is back, single file ask, then open spec boxes as they arrive, one box per patch, python check last. your review of a box checks its listed cases and what it breaks. anything new goes on the list unless it leaks a secret or breaks a job"

**What I did:**
- The `reviewer`'s landing review of the reminder unit found two bugs, both from its duplicate change, by reading. First, a tag that repeats a CLAUDE.md line still blocks a plain turn with the "end it again, fixed" ask. Second, in a plain turn a new rule wrongly read as a duplicate (same text with another scope, or a word subset through dedupe) is now only logged, so it's lost with nothing said. I sent both to the finishing session for its round 2.
- I swapped the reminder out and guard case (rebased, sha256 14f3a137…) in. `./test` passed all seven checks, and I started the `reviewer` on its landing review, briefed with the person's new rule: listed cases and breakage are open; anything else new goes on the list unless it leaks a secret or breaks a job.
- The job 5 session sent the README pass (sha256 7d3e9906…, matches), on 3cfe8ce. I told it the README lands after everything else and will need one rebase onto final main. It also reports its colon (clear-values) unit is parked on its person's call.

**Files changed:** the guard-case patch staged, uncommitted (DECISIONS.md, guards.py, main.py, store.py, tags.py, two test files); this entry.

**Where it stands:** waiting for the guard-case review. Queue: scope b, the reminder r2 when back, the single-file ask, spec boxes one per patch, the python check, then the README.
