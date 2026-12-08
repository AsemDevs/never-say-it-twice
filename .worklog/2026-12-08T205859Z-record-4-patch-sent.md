**Their words:**

> yes record #4, as a patch to slice 3, no commit from here. no fixes from this pane, i hand the findings to the builders myself

**What I did:**
- I checked finding #4 in the code. The Stop handler in the main hook keeps closing tags without checking `nominated`, and no hook module sends a `systemMessage`, so the person isn't shown a newly kept rule.
- I followed the earlier "patch sent" entry's way of working. I cloned committed main (`bb602a0`) into a new folder in the shared trials folder. I added one entry to DECISIONS.md under "Known limits kept here, not in the README", after "The tag's edges". It records #4, the person's call, and the three ways the review named, with none chosen.
- I saved the diff as a patch file in the shared trials folder (sha256 `db89349f…ec7e`). I sent the patch path, its sha256 and its base to the "slice 3: spec gaps and job 3" session to land. The send reached its inbox; whether it has read the message isn't known yet.
- I did not run `./test` or a reviewer in the clone; the change is docs only. I did not commit or push anything.
- I did not touch the main checkout. It holds uncommitted changes from another session.
- No fixes, per the person.

**Files changed:**
- this entry;
- in the trials clone: DECISIONS.md;
- in the shared trials folder: `security-4-record-on-bb602a0.patch`.

**Where it stands:** the record patch is with slice 3 to land. The other findings go to the builders through the person. This session's audit is done.
