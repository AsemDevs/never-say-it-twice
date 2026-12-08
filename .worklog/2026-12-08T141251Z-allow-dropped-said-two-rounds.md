**Their words:**

(none since the last entry)

**What I did:**

- **Shell check.** The last allow check (a general-purpose agent) found Claude can still pick the program that runs: `allow="Bash(touch prisma migrate dev*)"` was kept, because the prompt needs to name only the words after the first.
  - Per the person's call I removed `allow` entirely: store.py, tags.py and nominate.py are back to main; `_named_tool`, `plain_run` and the allow branch are gone.
  - Every write under a guard is now told, a tool's too. Claude is asked to leave generated files and say which tool made them.
  - Tests, DECISIONS and README are updated. The full ./test run was still going in the clone when I wrote this.
- **Said line.** Its fix check found more name forms still quoted:
  - pass/pw/pwd joined by `-` or `.` (`--db-pass`, `smtp.pass`);
  - standalone `pw`, and `PASS=`, `pass:`, `--pwd`.
  - That's two failed rounds on the same problem, so I stopped and asked the person.

**Files changed:** this entry only in this checkout. In the shell-check clone: main.py, shellwatch.py, store.py, tags.py, nominate.py (the last three back to main), DECISIONS.md, README.md, tests/test_plugin_shell_watch.py.

**Where it stands:**
- The shell check waits for its ./test run, then goes to slice 3 for landing.
- The said line waits for the person.
