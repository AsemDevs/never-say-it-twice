**Their words:**

yes plain, but let glob through, it only returns file names and loads nothing, and sonnet often globs before writing a new file. e stays for now, but after the fix only count an e pass if the rule was in context before the command.

**What I did:**

- Checked a saved variant e run first: session 1 there also edited `packages/cli/test/init.test.js`. So I let session 1 change anything inside `packages/cli` (a plain session 2 can't read it), plus the plugin's own files. Any other change, in any wording, makes the run invalid.
- Rebuilt f's grader on the plain rule. Before its first Write to the target, session 2 may only Read files outside `packages/cli` (paths normalised) and Glob, each call answered without an error before the next. Anything else makes the run invalid, with the call as the reason: Grep, Bash, a Read in scope, another tool, a failed call, or a call made alongside another. The first change to the target must still be a Write. Removed the wording-based leak and "shown" checks and the failed-call logic. "Rule in context" is now only a kept copy without `paths:`, or a Read of a rule file or a file in a copy's scope.
- Rewrote f's tests around the plain rule. They cover every case the two review rounds raised, plus a Glob passing through. One test reused a temp folder across subtests (a nit from round 1); `run_fw` now clears the snapshots before each case.
- README and DECISIONS: recorded the person's calls (plain with Glob; e unchanged; after the fix, an e pass counts only with the rule in context before the command) and my call to apply the same counting rule to f.
- `./test` passed, after I applied the formatter's layout by hand. Regraded the three saved e runs: identical. Started the reviewer; it is still running.

**Files changed:** evals/grade.py, evals/scenarios/job1-new-file.json, tests/test_evals_grade.py, tests/test_evals_run.py, evals/README.md, DECISIONS.md (uncommitted).

**Where it stands:** not finished: waiting for the reviewer on the rebuilt f.
