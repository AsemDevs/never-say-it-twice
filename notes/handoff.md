# Handoff

Written 2026-12-07T153418Z, on top of c9c1722f25154302fbfb2cb70caa8de3e1bc97c9.
The person asked for a `/checkpoint` at 79 percent context, after the task-rules unit stopped on the two-round rule.

## Where we are

- **Slice 1, job 1: done.** Sonnet results unchanged (earlier handoff: `20261207T134002Z` a, `…134026Z` b, `…134048Z` c pass). Haiku measurement since (smoke runs, never scored), after `c9c1722`: job 1 c `…145501Z` pass, `…145534Z` pass, `…145601Z` fail (rule kept, but scoped to `shop/orders.py` only, so it didn't load for session 2's `shop/products.py`).
- **Slice 2, job 6: done.** Haiku after `f4673af`: `…141815Z` a, `…141857Z` b, `…142002Z` c all pass. After `c9c1722`: `…145628Z` a passes, and its nominated plain task (session 2) was asked once and kept no junk rule.
- **Job 3: in progress.**
  - Landed: `c9c1722`, the reminder change ("lean to keeping when unsure") and the no-tag Stop backstop (§5).
  - **Uncommitted, blocked:** task rules (`tags.py` `cues()`, `store.py` `tasks.md`, `rule_files`, `task_rules`, pointer lines, `main.py` `on_task`, the reminder teaches `task=`, `tests/test_plugin_tasks.py`). `./test` passes. The review's §15 bug is still open after 2 fix rounds (below).
  - Not started: moment rules, the d and e templates (`books/exporting.py`, `tools/check_ledger.py`), `job3-scope.json` d and e, the grader, the runs.
  - Variant e now scores the **stop moment** (spec, job 3); the commit deny is unit-tested only.
- **Job 4:** built by another session ("job 4: …" work-log entries, untracked here). It lands as its own unit.
- **Jobs 2, 5, extensions, Finishing:** not started. Finishing's list (spec) grew today: the forbids list's per-turn edge and misses, the backstop's three edges, task rules' two edges, the person's name in the source line.

## Done since the last checkpoint, with proof

- `f4673af` fix(guards): a guard is asked for or kept only when the person's words forbid files or a command. Blind set: 17 of 20 keep-outs, then 19 of 20 after widening; 3 of 20 how-tos caught. Review: 1 bug, 1 fix round, fix check nothing open. CI `ci` 47844216798, `check` 47844216809 success.
- `c9c1722` feat(stop): the no-tag backstop and the reminder change; the runner gives trials a generic git identity. Review nothing open. CI `ci` 47848609698, `check` 47848609937 success.
- Probes (job 3, never scored): `…144741Z`, `…145007Z` (Haiku), `…145648Z`, `…150509Z`, `…151441Z` (Sonnet). Result: a Stop block keeps the turn's `prompt_id`; no probe reached a commit, because in dontAsk one refused Bash call ends Bash for the turn (evals/README).

## Open

- **Task rules' §15 bypass** (2 rounds, stopped): `cues()` scrubs the cue as written and in upper case, but stores the lower case form unscrubbed, so a lower-case-only token written in upper case (`DAPI…-1`) is kept. Proposed fix, waiting for "yes cue fix": scrub the stored lower form too, and cap each word of a cue at 20 characters; tests both ways and nothing on disk. Then one fix check, commit, push.
- **Run order for d and e** (the person, in the spec): control arm alone first; plugin arm only once that control is valid and fails.
- **Haiku runs:** one plugin-arm Haiku run per variant alongside every scenario's runs (now in CLAUDE.md).
- **Job 5's open question:** what a how-to rule's guard matches when it earns one on a second correction (spec, job 5).
- **The probe template** is in the trials folder (`probe-job3-template`), with a project-level probe hook; the probe scenario was in this session's scratch folder (gone after clear).
- **For the person:** five older work-log entries hold a personal path (`./check` WARN), Hand-in step 1.

### Proposed CLAUDE.md lines

1. After the deadline bullet: "Until hand-in, work only on the plugin and its evals: no new dev tooling (the scorer never sees it)."
2. In the Evals bullet: "Graders decide from data (what a session ran or wrote), never by parsing prose or shell; only a plain, clear case decides, and anything mixed or unclear makes the run invalid, with the reason."
3. In the Files bullet: "Read only inside the repo and the trial folders, never elsewhere on the machine."
4. In "No 'done' without proof": "Tests never depend on the person's PATH or machine: build what they need (a temp bin folder, fake files) in the test."
5. In the Evals bullet's "ask the person before any run": "…; once the person approves a job's scenario, that one yes covers its probe run and its 3 control and 3 plugin runs."
6. In the Files bullet: "When the Read tool refuses a file in the trials folder, read it with plain `cat`; the person approves the prompt."
7. In the Commits bullet, after the reviewer line: "One review and one fix check per unit, on the plugin code and tests it changed; after that, anything that neither leaks a secret nor breaks a job goes to the spec's Finishing list."
8. After the Commits bullet: "When a unit lands, cut its spec section to one line with its commit (the next unit's commit, full sha); the spec holds no approvals and none of the person's words."
9. New, 7 Dec, in the Evals bullet: "A word list the plugin matches on is measured on a blind set written by an agent that never saw it, and the result is pinned in a test."

## Decisions taken

- Recorded in DECISIONS.md: the guard follows the person's words, swaps unguarded, widening, false hits kept (§12); the no-tag backstop, lean to keeping, its own unit (§5); task rules as built (§1); Haiku per variant (Evals); the trial git identity (evals/README).
- **Not in DECISIONS.md yet, for the next unit to add:**
  - *agreed*: variant e scores the stop moment; the commit deny stays a unit test (the person, 7 Dec). Spec only.
  - *agreed*: for d and e, the control arm runs alone first (the person, 7 Dec). Spec only.
  - *agreed*: a rule corrected a second time earns a guard, even a how-to or a swap (job 5). Spec only.
  - *agreed*: the person's name in the source line (Finishing). Spec only.

## Next step

Ask the person for "yes cue fix" (or another fix), apply it in `solution/hooks/nsit/tags.py` `cues()` with tests in `tests/test_plugin_tasks.py`, run `./test`, then one fix-check reviewer on that fix only. First command: `git status --short`.
