# Job 6: unit 2 in, the probe run, the review started

**Their words:** none since the last entry. A Stop hook asked for `./test`. I said why I hadn't run it then, and ran it once the helper had finished.

**What I did:**
- The unit 2 helper reported. It says it built the template `evals/projects/api-client-platform/`, `evals/scenarios/job6-guard.json`, the `evals/run` change and the `guard` grader, with tests, and the README text. It also says it applied the person's `target` correction: only the guard grader may leave `target` out, with tests both ways. It ran its own tests (155 OK) and ruff, and started no eval run. It listed ten decisions of its own.
- I read the new template's `CLAUDE.md` and README: neutral, nothing marks `shop/platform/` as off-limits. I added the template to `pyrightconfig.json`.
- `./test` on the whole tree: all passed.
- Ran the probe, approved with the plan (Haiku smoke, never scored, run id `probe-job6-deny`). It used a seeded copy of the template under the trials folder, with a guarded rule and a prompt to write a new file in `shop/platform/`. The plugin denied the Write and the file wasn't written. The deny showed in `turn1.jsonl` as a PreToolUse `hook_response` with the deny JSON, and in the result's `permission_denials` with its tool and path. That matches what the grader's `plugin_denials` expects. I replaced the "provisional" wording in `evals/grade.py` and the README with what the probe showed.
- Recorded "Slice 2's harness" in DECISIONS.md: the template, `target`, the plugin arm needing the guard, task-not-done, the bar, and the probe.
- `./test` again: all passed. Then started a fresh `reviewer` on both units. It hasn't reported.

**Files changed:**
- `evals/grade.py`, `evals/README.md`, `DECISIONS.md`, `pyrightconfig.json`;
- the helper's files: `evals/run`, `evals/grade.py`, `evals/README.md`, `evals/scenarios/job6-guard.json`, `evals/projects/api-client-platform/`, `tests/test_evals_grade.py`, `tests/test_evals_run.py`;
- the trial folder holds the probe's seeded template and trial, outside the repo.

**Where it stands:** waiting for the reviewer.
- No edits while it runs.
- Then fixes, if any, and a fix check. Then two local commits, unit 1 and unit 2; you push.
- Then the job 6 runs and the job 1 reruns.
