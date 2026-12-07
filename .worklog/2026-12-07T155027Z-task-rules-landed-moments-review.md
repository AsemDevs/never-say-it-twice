**Their words:**

(none since the last entry)

**What I did:**

- The fix-check reviewer reported nothing open on the cue fix. I committed the task-rules unit as `c2b0e5c` and pushed it. CI's `check` (47856768385) and `ci` (47856768347) both succeeded.
- I asked the job 4 session whether its patch was final. It answered that the patch isn't final: it is staged on the commit before the task rules, it hasn't been proved on a fresh clone, two bugs from its last fix check are open, and it is waiting on the person's approvals. So I applied nothing. I told it which files moment rules would change.
- A researcher agent looked up the hooks docs for me. It reported that a SessionStart hook's plain stdout becomes context, that its sources are startup, resume, clear, compact and fork, and that PreToolUse input carries `prompt_id`.
- I built moment rules (job 3):
  - a `moment` attribute (`start`, `stop`, or a `Bash(…)` command), scrub-checked in every case;
  - the rules kept in `tasks.md` with an `applies at:` line;
  - a SessionStart hook for `start`;
  - a once-per-turn Stop block for `stop` when the turn changed files;
  - a once-per-session deny for a command moment;
  - one merged Stop block;
  - the reminder teaching the form.
- I added 15 tests and updated the hooks.json test. `./test` passed.
- I updated DECISIONS §1 with the cue fix, how moment rules were built (*mine*) and four agreed items from the spec. I ticked the spec's checklist line.
- I started one reviewer on the moment-rules unit. It is still running; I have no result yet.

**Files changed:** `solution/hooks/hooks.json`, `solution/hooks/nsit/main.py`, `solution/hooks/nsit/nominate.py`, `solution/hooks/nsit/store.py`, `solution/hooks/nsit/tags.py`, `tests/test_plugin_hooks.py`, `tests/test_plugin_moments.py`, `tests/test_plugin_store.py`, `DECISIONS.md`, `notes/spec.md`

**Where it stands:** task rules are done and pushed. Moment rules are waiting for the reviewer. Job 4 is waiting on the person's approvals in the other session. The d and e templates, the grader and the runs need the person's yes first.
