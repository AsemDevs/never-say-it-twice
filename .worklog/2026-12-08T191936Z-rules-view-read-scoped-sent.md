**Their words:**

scope read to both plugin folders, the rules folder and the never-say-it-twice folder, since the table also reads tasks.md and state.json there. show with one run that the table still fills with no permission prompt

(Also, from slice 3, the landing session: its landing review on main feaf933 found nothing open. On the person's call "fix read first", it asked for the skill's unscoped `Read` to be scoped. It added three more notes: the README states as fact two things only partly enforced; `\s` in the match takes Unicode spaces nobody probed; and the fixture can't be re-recorded once this lands.)

**What I did:**

- A researcher agent answered from the docs. `allowed-tools` only pre-approves and never restricts. A bare `Read` pre-approves reads of any path, outside the project too. Reads inside the working directory need no prompt. The docs don't say what a relative path in a skill's `allowed-tools` resolves against.
- Cloned main at feaf933 into the shared trials folder (`rules-view-r3/`) and applied the patch; it applied cleanly.
- Before the person's message I had dropped `Read` from the skill's `allowed-tools`. On their message I replaced that with `Read(.claude/rules/nsit/**), Read(.claude/never-say-it-twice/**)`, kept `Bash(ls .claude/rules/nsit)`, and pinned the line in the test.
- Slice 3's other notes:
  - the match now ends only at a space, a tab, a line break or the line's end;
  - four Unicode-space lookalikes joined the bar, and I re-recorded the fixture on feaf933's own hook, with my hook change stashed (478 entries, the same on two records);
  - the two README bullets now say what is enforced;
  - the fixture note needs no change.
- DECISIONS updated for each.
- `./test` in the clone: all seven checks passed.
- One Sonnet run (never scored), `/nsit-rules` in the seeded proof project, default permission mode: no permission denials, no tool errors, five reads all in the two folders plus the `ls`, the table right on all six rows, and no file changed. Claude also repeated the pending proposal from session start, so the window reopened at Stop, as on main.
- Wrote `rules-view-on-feaf933.patch` (sha256 80835ce6…), which applies cleanly to a fresh feaf933, and sent it to slice 3 with what changed since its review.

**Files changed:** this entry. In the shared trials folder: `rules-view-r3/`, the new patch, `rules-view-proof/run-proof.sh` (a clone argument) and the run's folder.

**Where it stands:** sent to slice 3 for its fix check and landing.
