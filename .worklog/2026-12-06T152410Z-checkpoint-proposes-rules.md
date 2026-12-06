**Their words:**

> small change, the checkpoint skill should list any standing instruction i gave this session as a proposed claude.md line under Open, not write it. merge into an existing line, never a new bullet if one fits, one-offs stay in the handoff. i approve them next session like reviewer.md lines and do these two now, merged not added: ask before any eval run (evals bullet), full sha from git rev-parse HEAD when checking ci (commits bullet)

**What I did:**

- In the checkpoint skill's Open item, I added a **Proposed CLAUDE.md lines:** sub-heading. It holds the session's standing instructions that aren't in CLAUDE.md yet, as wording merged into an existing line, for the person to approve next session. One-offs stay plain notes in Open.
- I merged the two rules into existing CLAUDE.md lines, adding no new bullets:
  - "ask the person before any run, smoke runs included" (Evals);
  - "Query `gh` by the full sha from `git rev-parse HEAD`, never a short one." (Commits).
- The reviewer agent ran 2 rounds with 1 fix round. Its three nits:
  - the sha wording was ambiguous;
  - the skill didn't exclude instructions already in CLAUDE.md;
  - proposals were mixed with questions in Open.
  
  I fixed all three.
- I committed `761fb48` with the previous work-log entry. `./test` and `git commit` exited 0. The person approved the push, and CI passed all 3 jobs.

**Files changed:** `CLAUDE.md` (outside the work-log block), `.claude/skills/checkpoint/SKILL.md`.

**Where it stands:** done. Escapes: 0. This entry stays uncommitted until the next unit.
