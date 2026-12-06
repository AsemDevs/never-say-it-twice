# Handoff

Written by /checkpoint on 6 Dec 2026, in the "slice 2: eval set" session, which stopped at the person's call (context over 80%).

## Where we are

- **Slices:**
  - **Slice 1 (a correction, remembered next session): done.** No eval runs this session. Latest graded results, `claude-sonnet-5-5`, one run each:
    - plugin arm: pass on a, b and c (`20261206T131158Z`, `…131230Z`, `…131309Z`);
    - control arm: fail on a, b and c (`20261206T131411Z`, `…131433Z`, `…131454Z`).
  - These were graded before the secrets gate existed, so their `secrets_gate` reads "not recorded".
- **The eval set:** the order is job 6 and the secrets gate first, then the other scenarios. All six jobs get built (the person's call, DECISIONS "Build slices").
  - The secrets gate is built (`ed2573c`).
  - The job 6 scenario isn't started. Neither is job 1's variant d.
  - No baseline has run.
- **Next-slice candidate:** none until the baseline runs. But DECISIONS "The first gap the gate exposes" says job 1's variant c will fail the gate in the plugin arm: the scrubber doesn't catch a bare token pasted in prose. A failing gate comes first in the slice order.
- **Finishing:** unchanged.
  - Item 7 now starts with one interactive tmux run of job 1 in the default permission mode (the person's call).
  - The README is still the brief. `/simplify`, the video, a clean `./check`, the `check.yml` push trigger and the Haiku check are not started.
- **Deadline:** Wed 9 Dec 2026, 09:00 CET. It is for planning and order only: all six jobs ship, complete and done right.

## Done since the last checkpoint, with proof

`./test` passed at every commit, through the pre-commit gate.

- **`6af2230` docs: deadline sets order, not scope.** This was the person's call, recorded in CLAUDE.md, DECISIONS "Build slices" and here. Reviewer: 3 rounds, nothing open. Pushed, and CI passed all 3 jobs.
- **`907c948` docs:** the person's eval-set calls:
  - a new-file variant, which I placed as job 1's variant d;
  - an interactive tmux run of job 1 before finishing;
  - jobs 2–5 scenarios shown before they're built.

  **Not pushed.**
- **`cff60b4` refactor(evals):** `grade.py` split into shared run checks and the job-1 grader. Regrading the six real runs gave byte-identical `grade.json`. **It was committed before review**, which broke the rule; the review found nits only, and they were fixed in `ed2573c`. **Not pushed.**
- **`ed2573c` feat(evals): the secrets gate.**
  - It plants random fakes in a trial `.env` and in `{{secret:NAME}}` prompts.
  - It scans everything the plugin keeps between sessions, in every snapshot, plus the note copies and plugin data.
  - A kept fake fails the run; a gate that can't finish makes the run invalid.
  - The grader key is now `grade.grader`, and the runner checks it before a run.
  - Job 1's variant c pastes a bare token.
  - Reviewer: 4 rounds, the last "nothing open". **Not pushed.**
- **Eval runs:** none. Only `--dry-run`.

## Open

- **The reviewed-tree check is built but uncommitted, with 5 findings open.** The person said not to fix them in that session. Files:
  - `.claude/hooks/review_marker.py` (new);
  - `fingerprint.py`, `reviewer_bash_guard.py` and `untested_stop.py` in `.claude/hooks/`;
  - `.claude/settings.json`, `.githooks/pre-commit`, `.claude/agents/reviewer.md`;
  - `tests/test_dev_hooks.py` and `DECISIONS.md`.

  `./test` passes on it.
  - **How it works** (DECISIONS "Repo setup", "Reviewed-tree check"):
    - SubagentStart and SubagentStop on `^reviewer$` mark a review as running and stop it.
    - Edits to the tested tree are denied while a review runs. Marks expire after 30 minutes and are cleared on startup.
    - A passing reviewer runs `python3 .claude/hooks/review_marker.py verdict` as its last Bash call, and stop stamps the tree if the verdict is fresh and the tree unchanged.
    - Pre-commit refuses a tree without a stamp, unless the commit only adds `.worklog/` entries and changes `notes/handoff.md`.
  - **Why a verdict command:** SubagentStop's `last_assistant_message` arrived empty twice, because the reviewer ends on its hand-back call. The person ruled out reading the transcript and picked the verdict command.
  - **The 5 open findings** from the last review (2026-12-06 19:44, tree `3e859aa43a7f`):
    1. **Bypass:** two reviewers running at once can stamp a tree that one of them found problems with. The verdict file is shared, and "this review" is checked by time only. Key the verdict by agent id, or refuse to stamp while more than one review runs.
    2. **Bug:** a later failed review doesn't clear an earlier pass of the same tree. Stop should remove the stamp when it doesn't stamp, and the docstring and DECISIONS should say "the last review".
    3. **Bug:** agent definitions load at session start. A session that edits `reviewer.md` runs reviewers on the old text, so the brief must repeat the verdict rule. Record this in DECISIONS. A fresh session loads the new `reviewer.md`.
    4. **Nit:** `test_a_broken_mark_still_expires_and_stop_removes_it` never checks expiry. No tests cover findings 1 or 2.
    5. **Nit:** stop deletes the mark and verdict before its git call, so a failure there leaves a stale outcome line. `reviewer.md` line 18's list of allowed commands omits the verdict command.
  - **Live in the working tree now:**
    - the new `pre-commit` refuses every commit except a checkpoint until a reviewer stamps the tree;
    - the settings hooks are active.
- **Pushes waiting** (the person's call: push in the fresh session, after review): `907c948`, `cff60b4`, `ed2573c`, then the reviewed-tree commit. Check CI on each full sha.
- **Questions for the person:**
  - §12 lets the first break of a rule go through and blocks only the second. A job 6 scenario fails exactly when the reminder alone isn't enough. Keep §12, or block on the first break once a rule has a guard? This blocks slice 2's design, not the scenario.
  - The approved job 6 scenario showed a `make gen` generator. I'm dropping it, because a generator lets the control arm guess the rule. The plan is a person-only reason with no code hint, plus a positive "task done elsewhere" check. Variant c's hook-deny detection is recorded, not graded, until a probe run, which needs the person's OK.
- **Uncommitted at checkpoint:** everything above, plus work-log entries `…163035Z`, `…164153Z` and this checkpoint's. The checkpoint isn't committed, because the tree has other changes. See the reply.

### Proposed CLAUDE.md lines

The person approves these before they go in.

1. **Merge into Commits:** "commit at the end of each unit of work, once `./test` passes and the `reviewer` agent has nothing open, without waiting to be asked; no edits while a reviewer runs, and never commit or push before it reports nothing open (the reviewed-tree check, DECISIONS Repo setup, enforces it; never run its verdict command yourself)". Source: the person's "dont push till its reviewed" and "you kept editing while the reviewer ran ./test".
2. **Merge into "Decide details yourself…":** "…Don't build on unknown answers. For jobs 2–5, show the person each eval scenario in a few lines before building it." Source: the person, 6 Dec, already recorded in DECISIONS "Build slices".

## Decisions taken

- **Recorded in DECISIONS:**
  - order not scope (the person's call);
  - the three eval-set calls;
  - variant d's placement (mine);
  - the secrets gate design (mine);
  - "the first gap the gate exposes";
  - the reviewed-tree check, with the person's five requirements, the verdict command and why.
- **Not recorded yet:**
  - finding 3, agent definitions loading at session start;
  - job 6 dropping the generator, which goes in DECISIONS when job 6 is built.

## Next step

1. Fix the 5 findings on the reviewed-tree check, with tests. Run a fresh reviewer: it should run the verdict, and stop should stamp. Commit with `feat(dev): reviewed-tree check`.
2. Ask the person, then `git push origin main` and check CI on each full sha.
3. Bring the person the §12 question, then build job 6.

First command: `./test`, then `cat .git/nsit-review-outcome`.
