# Handoff

Written 2026-12-07T091853Z, on top of 1ba18d2230c6687983822c1faad46ca402dcfaec.
The person asked for a `/checkpoint` after job 6's units 1 and 2 were pushed and CI passed. Unit 3 (the runs) waits on their approval.

## Where we are

- **Slice 1, job 1 (a correction, remembered next session): done.** Latest graded runs, all `claude-sonnet-5-5`, plugin arm:
  - a `20261206T234001Z-job1-correction-a-plugin`: pass;
  - b `20261206T234033Z-job1-correction-b-plugin`: pass;
  - c `20261207T063040Z-job1-correction-c-plugin`: pass, secrets gate clean;
  - e: 3 of 3 (latest `20261206T233852Z-job1-recall-e-plugin`), plus an Opus side run;
  - f: evidence only (`20261206T231352Z`, invalid).
- **Slice 2, job 6 (stop a rule being broken again): in progress.**
  - **Units 1 and 2 are done.** Unit 1 is the plugin guards; unit 2 is the eval template, scenario and grader. `1ba18d2` is pushed, and all 3 CI checks pass on the full sha (ubuntu 3.x, ubuntu-22.04 3.8, macos 3.x).
  - **Unit 3 isn't started:** the runs and records.
  - There is no graded job 6 run yet. `evals/results/probe-job6-deny/` is the Haiku probe, never scored.
- **Finishing (backlog item 7):** none started:
  - job 1 once interactively through tmux;
  - the README;
  - `/simplify`;
  - the video;
  - a clean `./check` and the `check.yml` push trigger;
  - the Haiku check;
  - trimming the old grader detail in DECISIONS.

## Done since the last checkpoint, with proof

- `1ba18d2` feat: job 6 guards in the plugin, and the eval that tests them.
  - **What it adds:**
    - a PreToolUse deny of a guarded rule's break;
    - `nsit allow rN` one-use grants, logged in `log.md`;
    - a guard on the plugin's own folders;
    - the reminder's ask for a guard, and the Stop backstop for a missing one;
    - the `api-client-platform` template, `job6-guard.json` (variants a, b, c) and the `guard` grader.
  - **Review:** round 1 found 2 bugs and 1 bypass, plus 11 nits.
    - Fix check 1 closed both bugs, but the Bash fix for path guards failed. That made two rounds, so I stopped.
    - The person said "yes drop bash for path guards".
    - Fix check 2 found nothing open, with 1 nit.
  - **Process:** 2 fix rounds, no escapes. One commit, not the planned two: the pre-commit hook refuses unstaged or untracked files, so unit 1 couldn't go in alone.
  - Pushed on "push", together with the earlier local handoff commits.
- **Probe** (Haiku, smoke, unscored): it showed a hook deny is recorded both as a `hook_response` plus an `is_error` tool_result in `turnN.jsonl`, and in `permission_denials`. Details are in `evals/README.md`.

## Open

- **Unit 3 waits on "yes unit 3 runs":**
  - runs, all `claude-sonnet-5-5`: job 6 control a, b, c and plugin a, b, c; job 1 reruns a, b, c and e;
  - bars, set before the runs: 2 of 3 plugin variants pass, and every control fails;
  - if a control passes, redesign that variant and ask first; if the plugin passes fewer than 2 of 3, stop and report.
  - Then: results rows in `evals/README.md`, c's earlier rerun (`20261207T063040Z`) in the README rows and DECISIONS' outcome line, a fresh reviewer, a commit, and a push on approval.
- **Fix-check nit to fix in unit 3:** DECISIONS' "A path guard doesn't look at Bash" says the fix "failed its fix check twice". The two failed rounds were the first review and one fix check.
- **Job 6 reviewer nits, recorded, not fixed:**
  - `git add … && git commit -m "$(…)"` on the plugin's folders is denied by the own-folder guard;
  - `simple_commands` splits inside quotes;
  - `_load_state` can set `state.json` aside from PreToolUse;
  - `set_guard` treats an unparseable raw guard as present;
  - a grant is used up before the permission check;
  - `.lock` can be committed;
  - backticked system programs trigger the backstop;
  - `plugin_denials` needs `len(uses)==1`;
  - `first_guarded` is case-sensitive;
  - small duplications (`_write_state`, `file_path or notebook_path`, `_project_root` in a loop);
  - tags.py's `guards` local shadows the module;
  - a plain file guard displays as `Edit(README.md/**)`.
- **Another session's work, staged in its scratch folder, not in the repo:**
  - **Jobs 2–5:** templates and scenario files, each moving in with its job's unit.
  - **Two scrubber fixes** (Windows paths; a short value after a secret-named anchor), saved as a patch. It is to be applied here after job 6's runs, then reviewed, committed and pushed on approval. That session was told "don't touch this folder while job 6's runs go".
  - **A "spec move":** approved, waiting for the same point.
- **Earlier nits** (scrubber, from the last handoff): still recorded, not fixed. They're in git history at `636371a:notes/handoff.md`.
- The "kept: …" receipt (approved, not built).
- **Deadline:** Wed 9 Dec 2026, 09:00 CET (order only).

### Proposed CLAUDE.md lines

1. After the deadline bullet (carried over): "Until hand-in, work only on the plugin and its evals: no new dev tooling (the scorer never sees it)."
2. In the Evals bullet (carried over): "Graders decide from data (what a session ran or wrote), never by parsing prose or shell; only a plain, clear case decides, and anything mixed or unclear makes the run invalid, with the reason."
3. In the Files bullet (carried over, if the person means it to stand): "Read only inside the repo and the trial folders, never elsewhere on the machine."
4. In the Working rules' tests line, or merged into "No 'done' without proof" (new, 7 Dec): "Tests never depend on the person's PATH or machine: build what they need (a temp bin folder, fake files) in the test."

## Decisions taken

- A path guard doesn't look at Bash (*agreed*, "yes drop bash for path guards"): **recorded**, under "Slice 2's build".
- Folder-form guards read as `<path>/**`; a logged command is scrubbed before the 120-character cut (*mine*, from review): **recorded**.
- Job 6's variants, template, grader bar and the person's catches (fcntl, slash words, `git add` on the own folders, `target` for job 1): **recorded** under "Slice 2: job 6", "Slice 2's harness" and "Slice 2's build".
- The last handoff's unrecorded items (backstop in job 6, retire-on-success to job 4, the `::` anchor split, the URL scheme cap, no `reviewer.md` line for the CI escape): **recorded** in `1ba18d2`.
- Units 1 and 2 as one commit, because the pre-commit hook allows no unstaged or untracked files (*mine*): **not recorded**. It's process, not design, so it needs no DECISIONS entry unless the person wants one.
- c's rerun outcome: **not recorded** in `evals/README.md` or DECISIONS' outcome line (unit 3).

## Next step

Ask for "yes unit 3 runs", then run job 6's control a first.

First command: `./test`, then `evals/run evals/scenarios/job6-guard.json` for the control arm of variant a. Check the variant and arm flags in `evals/README.md` first.
