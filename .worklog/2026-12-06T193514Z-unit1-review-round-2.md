# Unit 1: review round 1 fixed, round 2 running

**Their words:**

(none since the last entry)

**What I did:**

- The reviewer's round 1 on unit 1 reported six bugs and six nits. It confirmed the three runs show the escape. The bugs:
  - the README row said "nothing denied", but each run had two Bash calls denied in session 1;
  - `recall_miss` looked at only the first rule file;
  - the leaked-command check skipped all of `.claude/`;
  - a Read of the rule file didn't count as the rule being in context;
  - any mention of `npm test` counted, even a rejected one or a package run;
  - mentioning `quick-check` passed even when the reply recommended `npm test`.
- I fixed all six:
  - the grader now grades the command the reply recommends (its first command-like code span);
  - the wrong pattern covers the root run only;
  - every rule file holding the rule is checked, and a Read of a rule file counts;
  - only the plugin's own folders are skipped in the leaked-command check;
  - the README row now lists the denials.
- Each fix has a test.
- Two nits went away with these changes: the duplicated "everywhere" check, and the redundant term in `recall_miss`. Recorded, not fixed:
  - nothing flags a guessed answer;
  - `grade_command` copies `grade_helper`'s verdict ladder;
  - the one-off `from __future__` import in the test.
- I regraded the four saved runs. The result is unchanged: 3 of 3 `recall_miss`, each recommending `npm test`, and the smoke run invalid only as a smoke run.
- `./test` passed. I started reviewer round 2. It's running.

**Files changed:** evals/grade.py, evals/scenarios/job1-recall.json, tests/test_evals_grade.py, evals/README.md, DECISIONS.md, this entry.

**Where it stands:** waiting for reviewer round 2. Fix rounds so far: 1.
