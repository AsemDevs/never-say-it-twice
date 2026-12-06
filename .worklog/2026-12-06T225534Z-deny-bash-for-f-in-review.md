**Their words:**

yes deny bash. and run 1 says looking first doesn't save it: it saw init.js and still used console.error, so f stays.

**What I did:**

- Checked that the `claude` CLI has `--disallowedTools` (from `claude --help`). Like `--allowedTools`, it takes every value up to the next flag.
- `evals/run`: a scenario may now set `disallowed_tools`, a non-empty list of tool names, checked in `load_scenario`. It is passed as one comma-separated `--disallowedTools` value just before `--allowedTools`, which stays last. It is recorded in `summary.json`. Ad hoc runs never set it.
- `evals/scenarios/job1-new-file.json`: `"disallowed_tools": ["Bash"]`. A dry run shows `--disallowedTools Bash --allowedTools Read,Edit,Write,Glob,Grep` at the end of the command.
- Tests: the argv order with and without allowed tools, bad deny lists refused, and f's scenario loading with Bash denied.
- Docs: the README's tools note, f's section, and a results row for f run 1 (invalid: Bash looked first, mixed patterns). DECISIONS records "yes deny bash" and the person's reading that f stays.
- `./test` passed. Started the reviewer; it is still running.

**Files changed:** evals/run, evals/scenarios/job1-new-file.json, tests/test_evals_run.py, evals/README.md, DECISIONS.md (uncommitted).

**Where it stands:** not finished: waiting for the reviewer, then commit, push (which prompts) and f ×3 rerun, which the person approved with "yes deny bash".
