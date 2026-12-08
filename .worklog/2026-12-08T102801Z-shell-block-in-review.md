**Their words:**

yes go on shell block

**What I did:**

- I ran `./test` in the scratch clone. 4 checks failed:
  - the clone's git hooks were off, so I ran its `./setup`;
  - two lines needed formatting;
  - one lint rule wanted two branches merged; I moved them into a small helper;
  - one unit test: `cd .claude/rules && rm -r nsit` was not denied, because the own-files check left early when the command didn't spell out the plugin's folder name whole. It now reads any call that names a part of it.
- From the 7 Dec entry in DECISIONS (that attempt misread `>` and quotes inside arguments), I added read cases as tests:
  - a grep for a `>` string, a commit message with `>`, an echo with `rm -rf` in quotes, `xargs grep`, `bash -c 'cat …'`;
  - write cases: `xargs rm`, `bash -c 'echo > …'`, `$(rm …)`, a quoted target.

  Two read cases failed, both a `>` inside quotes. I fixed them by finding redirects on a copy with the quoted text masked.
- I updated DECISIONS (the path-guard bullet, now the person's 8 Dec call with my reading details and its gaps; the own-folders bullet), the README known-limits line and the `guards.py` docstring.
- `./test` in the clone: all 7 checks passed.
- I started a reviewer stand-in on the clone's diff in the background. It has not reported yet.

**Files changed:** this entry only, in this checkout. In the scratch clone: `solution/hooks/nsit/guards.py`, `solution/hooks/nsit/main.py`, `tests/test_plugin_shell_writes.py`, `tests/test_plugin_guards.py`, `DECISIONS.md`, `README.md`.

**Where it stands:** not finished. Waiting for the reviewer stand-in's report.
