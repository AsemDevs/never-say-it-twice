**Their words:** lead counts. and in the limits rework, leave out letter case, two guards, the lock race, scope forms, the uppercase guard id, a broken state.json, R2 read as an id and the brace cap: they are being fixed

**What I did:**
- The fix check on the scrubber bullet found nothing open, and the combined clone's `./test` passed everything but the git-hooks check (fresh clone). Then this message came, so I didn't send the patch I had just written (`readme-trim/readme-trim-r2-after-batch2.patch` in the shared trials folder).
- "lead counts": I merged four Known limits bullets so the bold lead plus the body is at most two sentences: Claude decides, guards, the scrubber, smaller models. The guards bullet lost "and Claude does the undo"; the smaller-model bullet keeps its "when your words never named the file" condition.
- The eight items: none of them is in my Known limits rework or in my two new DECISIONS bullets; they appear only in slice 3's staged batch, as fixes. So nothing to take out; the fix check confirms that too.
- A fresh fix check is running on the four merged bullets; I'll rerun `./test` after.

**Files changed:** in the combined scratch clone: `README.md`. In the shared trials folder: the r2 patch, superseded and not sent. In this checkout: this entry.

**Where it stands:** not finished: waiting on the fix check and `./test`, then the r3 patch goes to slice 3.
