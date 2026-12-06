# Unit 1: build slices

**Their words:** none since the last entry. This reply carried on with the approved plan.

**What I did:**
- **Wrote unit 1.** DECISIONS.md swaps the layered "Build order" for "Build slices":
  - what was agreed with the person, and what is mine;
  - slice 1's scope and the parts left out;
  - known gaps until SessionStart exists;
  - the pass bar, where every variant must fail in the control arm;
  - how the evals pick later slices;
  - fake secrets built only at runtime;
  - the old order kept as a backlog, with Finishing last.
  I also added an Unknowns row on whether a scoped rule loads before Claude creates a new matching file.
- **Matching updates.**
  - CLAUDE.md's commit rule: every unit ends with a push the person approves, and a `/checkpoint` commit stays local until the next push. This puts the person's instruction in writing.
  - The `/checkpoint` skill's "Where we are" now reports slices, grades and Finishing.
  - The handoff's stale lines and next step.
  - A CI comment.
- **Review.** The `reviewer` agent first raised 10 findings (2 bugs, 8 nits), then one more nit. I fixed each. It then said "nothing open".
- **Commit and push.** `./test` passed and I committed `ef225b1`, together with the two earlier work-log entries. The push asked first, the person approved it, and it went through: `a3d8f0c..ef225b1`.

**Files changed:** DECISIONS.md, CLAUDE.md, notes/handoff.md, .claude/skills/checkpoint/SKILL.md, .github/workflows/ci.yml, two earlier work-log entries (all in ef225b1); this entry.

**Where it stands:** unit 1 is done and pushed. Waiting for the person to run `/checkpoint`. Unit 2, the eval harness for slice 1, is next.
