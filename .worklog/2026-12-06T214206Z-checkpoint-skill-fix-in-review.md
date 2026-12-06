**Their words:**

read notes/handoff.md and continue unit 2 with f. on the checkpoint mismatch: skill only, /checkpoint stops adding to DECISIONS. your three f changes are fine.

**What I did:**

- Read the handoff, the grader, its tests, the runner's scenario loading and the cli-workspace template. Asked the advisor about the plan; it agreed and flagged traps for f's grader (the `.py`-only call counters, grading the first Write's content rather than the end snapshot, a `right` pattern that also takes destructured `stdout.write`).
- The checkpoint mismatch, skill only: the checkpoint skill no longer edits DECISIONS.md. It lists unrecorded decisions in the handoff instead, and its commit condition names only the handoff and `.worklog/`. The gate is unchanged.
- DECISIONS: recorded that call under "A checkpoint", and marked variant f's three calls as agreed, with the person's words.
- `./test` passed. Started the reviewer on this docs unit; it is still running, so nothing is committed yet and I'm making no edits until it reports.

**Files changed:** .claude/skills/checkpoint/SKILL.md, DECISIONS.md (notes/handoff.md from the last checkpoint rides along unchanged).

**Where it stands:** not finished: waiting for the reviewer on the docs unit, then commit, then building variant f.
