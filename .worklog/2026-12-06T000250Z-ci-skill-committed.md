# CI and /checkpoint committed, docs in review

**Their words:** (no new messages since the last entry)

**What I did:**
- **CI.** The `reviewer` agent found one real CI problem: a failed installer download would leave the install step green. I added pipefail and a version check, then committed CI as `7857d2d`.
- **/checkpoint review.** I restored the skill and confirmed I can't start it myself: Claude Code refused, saying it is for the person only. The `reviewer` agent found ordering problems: a stale staged copy, the log entry written before the commit, and the stop hook tripping on a no-commit path. It also flagged `git -C` and a formatting slip.
- **/checkpoint fix.** I rewrote the steps: write the files, run `./test`, check status again, commit, write the log entry last. Committed as `98f820f`.
- **Docs.** I restored CLAUDE.md and DECISIONS.md from the stash. Edits:
  - the Haiku pass is labelled as a separate check before hand-in, outside the scores;
  - a short "Repo setup" decisions block records no extra hook-skip guard, the permission-only read fence and the fixed eval model;
  - the CLAUDE.md eval rule matches.

  `./test` passes, and the `reviewer` agent is checking the docs unit.

**Files changed:** .github/workflows/ci.yml (7857d2d), .claude/skills/checkpoint/SKILL.md (98f820f); staged: CLAUDE.md, DECISIONS.md.

**Where it stands:** not finished. Waiting for the docs review. The owner-name change is the last unit in the stash.
