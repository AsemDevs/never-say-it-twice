**Their words:** none since the last entry. A stop hook asked for `./test`. I said why I wasn't running it in this checkout and showed the runs in the two scratch clones instead.

**What I did:**
- The pre-check merge's fix check found 1 bug, which I made. When I resolved the DECISIONS conflict, I cut only the end of main's old "A path guard doesn't look at Bash" bullet. Its start was left joined to round 2's copy of the same bullet, so the bullet appeared twice on one line. I removed the duplicate. Everything else in the merge checked out: `on_pretool` keeps all of batch 6, grants are all or none for a refusal before the call too, and the new test tail catches a lost `allowed` line. A fresh `./test` is running in that clone.
- The anchor rebuild's fix check found nothing open. Its notes:
  - two DECISIONS sentences were now partly stale: the nested `web/dist` one, and the rename lookups' "every other git call" one. I fixed both;
  - an outer repo that ignores the project folder, and an ignored folder holding a force-added file, both keep the old behaviour (safe side).
- I added the approved "fetch" line to the anchor clone's `reviewer.md`.
- Both patches change the same `reviewer.md` line, so I'll build the anchor patch on top of the pre-check patch.

**Files changed:** this entry. In the scratchpad clones: DECISIONS.md in both, and `.claude/agents/reviewer.md` in the anchor clone.

**Where it stands:** not finished. Next: `./test`, then stack the anchor patch, then one fix check of the doc and merge fixes, then save both patches and send them to slice 3.
