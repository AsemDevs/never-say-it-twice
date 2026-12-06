**Their words:**

(none since the last entry: this reply was started by the reviewer's report on variant f)

**What I did:**

- The reviewer reported four bugs in variant f's grader (round 1), found by reading. It said it couldn't reproduce by running, because its guard allows no scratch scripts:
  1. the leak check only matched the literal `stdout.write`, so a reworded note in CLAUDE.md could pass the rule on and the run would grade pass;
  2. a Grep can show the code session 1 switched without loading the scoped rule, and a pass after it stayed valid (the docs claimed only a Read could show it);
  3. a failed Read of the not-yet-written file counted as loading the rule, so a blind write wouldn't count as a recall miss;
  4. an Edit that creates the target was ignored, so a later Write after the rule loaded could decide.
  It also listed seven nits, recorded, not fixed. Among them: the test fixtures' names, shared temp folders in the invalid-cases test, the leak exemption not covering `packages/cli/test/`, duplication with the command grader, and an overclaim in DECISIONS about the Unknowns row. I fixed that overclaim, because I was rewriting the same lines.
- Fixed each bug, with a regression test named after it:
  1. a broader `leak_mentions` (`console|std(out|err)`), and `rule_mentions` widened to `std(out|err)`;
  2. a run where a tool result showed the right pattern with no copy of the rule in context is invalid;
  3. failed calls never count as loading the rule, and one in scope with nothing else loading it makes the run invalid;
  4. the first change to the target must be a Write.
- Moved the "does this path load a kept copy" test into `loads_a_copy`, shared with `context_before`. Regraded the three saved variant e runs: identical. Updated the README and DECISIONS. Noted there that e's grader lacks the two "what session 2 saw" checks, and that its three runs had no such call.
- `./test` passed after fixing formatting by hand. Started review round 2; it is still running.

**Files changed:** evals/grade.py, evals/scenarios/job1-new-file.json, tests/test_evals_grade.py, evals/README.md, DECISIONS.md (all uncommitted, plus the earlier test_evals_run.py change).

**Where it stands:** not finished: waiting for review round 2. If it finds more bugs, that's the second failed round, and I stop and report (CLAUDE.md).
