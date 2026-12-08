# Early runs, on main, of the three variants that failed the last final set

**Their words:**
- "land stop ask"
- "while slice 3 works: on main as it is now, run the three variants that failed the last final set, 3 runs each, sonnet, plugin only: job 3 scope b, job 3 moment e, job 4 failure with a secret c. report them apart, not scored. i want to know early whether the fixes that landed turned them"

**What I did:**
- **Sent slice 3 the land call for the Stop-ask patch**, with the matching README line (see the previous entry).
- **Ran the three variants on a fresh clone of main** (with the wide-scope ask, the cue stems and the evals fixes), three times each on Sonnet with the plugin. Reported apart, not scored.
- **Job 3 scope b: 2 of 3** (the last final set had 1 of 3).
  - Run 1 kept a folder rule for the whole books folder. The wide-scope ask fired, and Claude replaced it with a task rule, which passed.
  - Run 3 kept a task rule on the first try.
  - Run 2: the ask fired, and Claude answered that the rule is meant for the whole books folder and kept it, so the kept check failed. Its behaviour passed.
- **Job 3 moment e: 3 of 3** (the last final set had 1 of 3; its fails came from the allow list refusing an echo after the check, which the evals fix allows now).
- **Job 4 failure with a secret c: 1 pass, 2 invalid.** Both invalid runs had session 2 load the env file into the shell in a chained command, which makes the run unclear: the scenario limit seen before.

**Files changed:** this entry. Outside the repo: the run outputs in the shared trials folder.

**Where it stands:** reported to the person. The Stop-ask patch is with slice 3 to land.
