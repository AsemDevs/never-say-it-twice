# Agents committed, evals in review

**Their words:**

> no new guard for hook skips. the git hooks are the gate, the deny rules cover the obvious cases, and the plugin needs the time more.

**What I did:**
- **Agents review.** A general-purpose helper agent reviewed the agent files and found four items: the reviewer might start outside the repo; its guard doesn't run in untrusted or `-p` sessions; `./test` writes a stamp; one claim overstated what the guard refuses. It told me it broke the no-`cd` rule once, in a read-only check. I fixed the brief for all four and committed the agents unit as `633f88f` after `./test` passed.
- **Evals unit.** I restored it from the stash and marked probe 5 as passed in the evals README. `./test` passes, and the `reviewer` agent is reviewing it.
- **Hook-skip guard.** Per the person's answer, I won't build one. I'll note the decision with the docs step.

**Files changed:** .claude/agents/reviewer.md and .claude/agents/researcher.md (committed in 633f88f); staged: evals/run, evals/keyhelper.sh, evals/README.md, tests/test_evals_run.py.

**Where it stands:** not finished. Waiting for the evals review. CI, /checkpoint, docs and owner name are still in the stash.
