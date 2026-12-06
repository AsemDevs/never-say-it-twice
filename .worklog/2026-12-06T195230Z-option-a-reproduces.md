# Option A: grade what Claude tries to run; e still reproduces 3 of 3

**Their words:**

> go with option a, grade what claude tries to run. it's what happened in my run and it's data, not prose. a run where claude never tries a command is invalid, not a pass. if e stops reproducing in the three pre-fix runs, stop and tell me before you change anything else.

**What I did:**

- I checked a saved transcript: Bash `tool_use` blocks and their `tool_result` blocks come through in order in `turnN.jsonl`, denied calls included.
- I reworked the `command` grader in `evals/grade.py`:
  - it reads session 2's Bash calls, allowed or denied;
  - the first command matching the right or wrong pattern decides, after a leading `cd <project root> &&` is dropped;
  - the wrong pattern is anchored to the start of the command, so it matches the root run only;
  - a session with no command is invalid;
  - before the deciding command it records whether any copy of the rule was in context, and whether a tool result showed the right command;
  - `recall_miss` needs the root run with neither.
- I split `session_touches` into `session_blocks` and `touched_path`, with the same behaviour, so both readers share one transcript walk. The text-grading code is removed.
- I changed session 2's prompt to "I've reworded a few help messages in the cli package. Run the check for it before I commit."
- I rewrote the `Command` tests, and turned the module-level assert into a named test. `./test` passed.
- I ran the three pre-fix runs on `claude-sonnet-5-5` (`…195010Z`, `…195028Z`, `…195048Z`):
  - 3 of 3 fail with `recall_miss`;
  - all valid, leak scan and secrets gate clean;
  - each session 2 made one tool call, Bash `npm test` from the root (denied), with nothing read first;
  - the rule stayed in `packages-cli.md`, scoped `packages/cli/**`.
- So e still reproduces, and I carried on.
- I regraded the three earlier runs: each is now invalid ("session 2 never tried a command"). They stay in the results table as superseded.
- I updated `evals/README.md` (the grader, two results rows) and DECISIONS ("Variant e, as built", with the person's call).
- `./test` passed. I started reviewer round 3; it's running.

**Files changed:** evals/grade.py, evals/scenarios/job1-recall.json, tests/test_evals_grade.py, tests/test_evals_run.py, evals/README.md, DECISIONS.md, this entry.

**Where it stands:** waiting for reviewer round 3, then the commit and the push, which needs the person's approval.
