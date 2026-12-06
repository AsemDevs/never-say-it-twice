---
name: checkpoint
description: Write a handoff note for the next session to notes/handoff.md, commit it, and tell the person to /clear. Only the person starts this.
disable-model-invocation: true
---

Write a handoff so a fresh session can carry on without this conversation. House rules apply: change files only with Edit or Write, run commands from the repo root as plain `git ...` and `./test`, and never `cd` (CLAUDE.md: `git -C` is only for other folders).

1. Gather facts, don't recall them:
   - run `date -u +%Y-%m-%dT%H%M%SZ`, `git rev-parse HEAD`, `git log --oneline -15` and `git status --short`;
   - note whether DECISIONS.md already has uncommitted edits before you touch it;
   - read the latest `evals/results/*/summary.json` run ids, and any `grade.json` next to them;
   - read "Build slices" in DECISIONS.md.
2. Overwrite `notes/handoff.md` with the Write tool. Keep it short and factual: current state, not history, which stays in git and the work log.
   - **Header:** the first line under the title is `Written <time from date -u>, on top of <full sha from git rev-parse HEAD>.`, then one line on why the checkpoint was asked for. The sha is the commit this handoff was written on; the checkpoint commit itself comes after.
   - **Where we are:**
     - each slice built so far, marked done or in progress, with its scenario's latest graded result (from `evals/results/*/grade.json`, if any);
     - the candidate for the next slice, if the eval set has run;
     - the state of each Finishing item.
   - **Done since the last checkpoint, with proof:** commits and eval run ids with model and outcome.
   - **Open:** unfinished work, unresolved reviewer findings, failing or skipped checks, and questions waiting for the person.
     - Under its own sub-heading **Proposed CLAUDE.md lines:** each standing instruction the person gave this session that isn't in CLAUDE.md yet, as proposed wording merged into an existing line (a new bullet only when none fits). Don't write it into CLAUDE.md: the person approves it next session, like a `reviewer.md` line.
     - One-off instructions go in Open as plain notes, not proposals.
   - **Decisions taken:** for each, say whether it is recorded in DECISIONS.md. If one isn't, add it there now (marked *mine* or *agreed*), but only if DECISIONS.md had no uncommitted edits before; otherwise list it in the handoff for the person.
   - **Next step:** the exact next thing to do, and the first command to run.
3. Run `./test` now, after the writes, so its result covers exactly what will be committed. Add that result to the handoff only if you edit nothing else afterwards.
4. Run `git status --short` again. Commit (`git add -A`, then `git commit -m "docs: checkpoint handoff"`) only if `./test` passed and the only changes are `notes/handoff.md`, your own DECISIONS.md addition and `.worklog/` entries. Otherwise don't commit, and say in the reply what is uncommitted and why.
5. Write this reply's work-log entry last, saying what actually happened, including the commit hash or why there was none. It stays untracked until the next commit, which is fine: the stop hook ignores `.worklog/`.
6. End the reply with: "Checkpoint written to notes/handoff.md. Run /clear to start fresh; the next session reads it first."
