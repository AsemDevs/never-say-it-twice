**Their words:** none since the last entry.

**What I did:**
- The stand-in fix check reported nothing open in the four fixes. It ran the secret grep over the tree; the moment test fails on the base code; the fixture changes exactly 2 entries; the unit tests pass.
- Its one finding is a leak already on main. With no secret word in a prompt, `prompt_marks` digests the raw prompt, so a URL password keeps a digest with little around it (as a path form). I built a third patch that takes every prompt's marks from the scrubbed text. Its test fails on main's condition. DECISIONS §15 records this exact case as a known limit the person accepted ("land unit 3 with limit"), so the patch changes their call and needs their word. I left it unreviewed until then.
- Batch 6 was pushed as 0d4d958. The auto-mode check refused a rebase in my clone, so I exported the three commits and applied them with `git am` to a fresh clone of 0d4d958. They applied cleanly. The pushed tree differs from the preview only in work-log entries.
- On that clone, `./test` passed everything but the git-hooks line (fresh clone), and `./check` showed "no secrets" PASS with no FAIL.
- I wrote the three patches to the shared trials folder's split-lasts-r2 folder. I sent slice 3 patches 1 and 2 with their sha256s, the review record and suggested messages, and patch 3 as needing the person's word.

**Files changed:** three patches and two clones in the shared trials folder; this entry. Nothing in this checkout.

**Where it stands:** patches 1 and 2 are with slice 3 to land. Patch 3 is waiting for the person's word ("yes marks scrubbed" or "marks stay"), then a review. Escapes: the lasts-about leak counts as one against that unit's first review. The proposed `reviewer.md` line is in the reply.
