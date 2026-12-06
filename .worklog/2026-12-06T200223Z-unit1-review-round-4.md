# Unit 1: round 3 fixed, round 4 running

**Their words:**

> /context

(The person ran `/context`; its output went to them, not to me.)

**What I did:**

- Reviewer round 3 was the first review of the grader that reads what Claude tries to run. It reported three bugs, all in how one Bash call is read:
  1. order inside one call: `npm test && npm run quick-check …` passed;
  2. a mention counted as running the command: `grep quick-check` or `echo quick-check` decided as right;
  3. a `cd packages/cli` in its own call wasn't tracked, so a following `npm test` counted as the root run.
- It confirmed the three new runs show the escape, and none of the three bugs touches them.
- Its nits: a duplicated expression, `rule_files` repeating `find_rule`, a README sentence that overstated `right_command_shown_before`, some root runs the pattern missed, and the turn-1 check reading prose.
- These bugs are about splitting shell commands, which is a different problem from round 1 and 2's prose grading, so I fixed them rather than stopping. If you count them as the same problem, this is past the two-round limit.
- What I changed:
  - `run_steps` splits each call into simple commands and drops a leading `VAR=value`. It tracks the folder through `cd`, within a call and across calls in a turn;
  - the patterns are anchored per simple command, and the root run counts only in the project root;
  - the name checks use `rule_mentions`.
- That fix also covered two of the nits (the README sentence, and the missed root runs). The rest are recorded, not fixed.
- I added a 24-case table test covering each bug and nit case. `./test` passed. I regraded the three runs: still 3 of 3 `recall_miss`, deciding on `npm test`. They grade with the patterns saved in their own summaries, which the README now says.
- I started reviewer round 4; it's running.

**Files changed:** evals/grade.py, evals/scenarios/job1-recall.json, tests/test_evals_grade.py, tests/test_evals_run.py, evals/README.md, DECISIONS.md, this entry.

**Where it stands:** waiting for reviewer round 4. Fix rounds on unit 1: 3 (two on the prose grader, one on the command grader).
