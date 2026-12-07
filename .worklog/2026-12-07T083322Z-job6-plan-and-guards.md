# Job 6: plan, then unit 1 (the plugin's guards) built; unit 2 with a helper

**Their words:**
- "read notes/handoff.md and plan job 6 from the scenario and my calls in it. give me a time estimate. local commits only, i push."
- "ok. variants a b c and the job 1 reruns are fine. build unit 2's template, scenario and grader with a subagent while you do unit 1, the files don't overlap. tests must not depend on my PATH."
- "four things before the review, fcntl at the top of store.py kills the whole plugin where it's missing. the guard ask fires on any word with a slash like and/or. the own-folder bash block also stops git add and git diff on the rules folder. and evals/run made target optional for job 1 too."

**What I did:**
- Read the handoff, DECISIONS, the plugin's hooks, the eval runner, the grader and job 1's scenarios. Wrote a plan in three units: plugin guards; template, scenario and grader; runs and records. It includes the variant prompts and an estimate of about 7 to 10 hours. The person approved it. The plan file is outside the repo.
- Ran `./test` as a baseline: all passed.
- A `researcher` agent confirmed from the hooks and permissions docs:
  - the PreToolUse deny JSON, and that it runs before the permission check;
  - the Stop block JSON;
  - that `Edit(...)` covers Write and NotebookEdit;
  - the Bash ` *` and `:*` forms.

  It found no doc on whether PreToolUse hooks for calls made together run at the same time.
- Built unit 1 myself:
  - `guards.py`: parsing, matching, and the "names a command or a path" test;
  - a `guard` tag in `tags.py`;
  - guards, `set_guard`, `rule_for` and grants in `store.py`, with `log.md`;
  - PreToolUse, `nsit allow` and the missing-guard Stop backstop in `main.py`;
  - the reminder's guard clause;
  - the PreToolUse entry in `hooks.json`;
  - tests in a new `tests/test_plugin_guards.py`, plus the existing hook and nominate tests.

  The "is it a program" check takes a PATH argument, so the tests ask a folder they make, never the PATH of whoever runs them.
- Fixed the person's first three points:
  - `fcntl` is now imported only where it exists, tested with a plugin copy whose `fcntl` can't load;
  - a slash word counts only when it, or its first folder, exists in the project (`and/or` no longer does);
  - `git add`, `diff`, `status`, `log` and the like on the plugin's folders now get through.
- Sent the fourth point, about `target` staying required for job 1's graders, to the unit 2 helper. It owns `evals/run`.
- Recorded in DECISIONS.md:
  - slice 2's calls and build;
  - the handoff's unrecorded decisions: the backstop in job 6, retire-on-success moved to job 4, the anchor split (§15 (c) reworded), the 32-character URL scheme cap, and the CI escape with no reviewer line.
- A general-purpose helper agent is building unit 2 (the template, scenario, runner change, grader and README text) and hasn't reported yet.
- Plugin tests: 197 ran, OK. Ruff format and check are clean on the plugin and its tests.

**Files changed:**
- `solution/hooks/nsit/guards.py` (new), `solution/hooks/nsit/store.py`, `solution/hooks/nsit/tags.py`, `solution/hooks/nsit/main.py`, `solution/hooks/nsit/nominate.py`, `solution/hooks/hooks.json`;
- `tests/test_plugin_guards.py` (new), `tests/test_plugin_hooks.py`, `tests/test_plugin_nominate.py`;
- `DECISIONS.md`;
- the helper is changing `evals/` and `tests/test_evals_*.py`. Its report will list them.

**Where it stands:** not finished.
- Unit 1's code is done, but it isn't reviewed or committed.
- Waiting for the unit 2 helper. The reviewed-tree check fingerprints the whole tree, so the review comes once both units are in place.
- Then the probe run (Haiku, never scored), the grader adjusted to what it shows, the reviewer, and local commits only. The person pushes.
