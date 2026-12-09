**Their words:** "wrong entry. your handover is 2026-12-08T234911Z-handover-precheck-anchor, not the units one, units 6 and 7 belong to another session. do what yours says: pre-check round 3, only the two findings, a failing test first for each, then the anchor rebuild once the stale rename lands"

**What I did:**
- My previous entry resumed from the wrong handover, the units session's. This session's own handover is the pre-check and anchor one, and I worked from that.
- **Pre-check round 3.** In a fresh scratch clone on 643bb3e, I applied round 2. Its README change belonged in `docs/how-it-works.md` after the README split, so I moved it there and fixed the job 6 table row. I wrote two failing tests first:
  - `git checkout` with globs and paths after its first word;
  - `git clean -e`/`--exclude`.
  The tests failed on 10 cases. Then I made the fix in `shellwrite.py`, with DECISIONS and the docstring to match. `./test` passed apart from the clone's hooks check, and `./check` had no FAIL.
- A general-purpose fix-check agent, briefed with reviewer.md, found nothing open. It left three notes, which I recorded in DECISIONS as known limits:
  - a commit written with `{` (`@{-1}`) is refused from inside the folder;
  - short-option clusters (`-qb`, `-fdxe`) are misread;
  - a deleted file given as the only word goes through.
- **The stale rename landed** in 0d4d958, batch 6. I replayed rounds 2 and 3 onto it.
  - Batch 6's all-or-none grants conflicted in `main.py`. I merged them: the pre-check feeds the same loop, and a call that took every grant isn't told after it.
  - Batch 6's own grant test assumed a plain `cat >` reaches the check after the call, so I switched it to a script. I added a pre-check tail and confirmed that tail fails if the merged line is removed.
  - `./test` passed apart from the hooks check, and `./check` had no FAIL.
- **The anchor rebuild,** in a fresh clone on 0d4d958. I applied the anchor patch and kept main's `_git_env`. `Files.ignored()` now uses main's `partial_clone`, so there is one check, not two. I updated the DECISIONS wording and added an older-git case to the partial-clone test. That test fails if the skip is removed; I tried it and put the skip back. `./test` passed apart from the hooks check, and `./check` had no FAIL.
- I started two general-purpose fix checks, one on the anchor rebuild and one on the pre-check merge. Both are still running.

**Files changed:** this entry. In the scratchpad: clones `pc3` and `an3`, and the diffs `precheck-r3-on-0d4d958.diff` and `anchor-r2-on-0d4d958.diff`. Nothing changed in this checkout apart from this entry.

**Where it stands:** not finished. I'm waiting on the two fix checks. Then the patches get saved with their sha256 to the shared trials folder and sent to slice 3. The approved "fetch" line for reviewer.md goes with the anchor patch.
