**Their words:**

yes round 2 shell block

**What I did:**

- Tests first: I added the fix check's cases, which failed (21 sub-cases).
  - writes: loop variables (`for … do sed -i "$f"`, `while read f; do rm "$f"`, and the plugin-folder forms main denied), `sed --in-place=`, `find -fprint`/`-fprintf`/`-fls`, `gawk -i inplace`, a line continuation with no indent, a quote nested in `$(…)` inside double quotes;
  - reads: loops that only read, a single-quoted commit message with backticks, a quoted heredoc body with `$(rm …)`.
- Fix round 2, in `guards.py`'s shell reader:
  - one stack-based scanner now drives the masking and a new substitution finder, which skips single quotes and quoted heredoc bodies;
  - line continuations are joined;
  - a `for` variable's hint is its list, and a `read` variable's hint is the whole call;
  - the three write forms are modelled.
- One point differs from the fix check's note: the shell runs backticks inside double quotes, so `git commit -m "… \`rm -rf …\`"` really deletes. I kept that one denied and pinned it with a test.
- The tests pass, and `./test` in the clone passes all 7 checks after one formatting fix. I updated the DECISIONS bullet.
- I started a last fix-check stand-in in the background. It has not reported yet.

**Files changed:** this entry only, in this checkout. In the scratch clone: `solution/hooks/nsit/guards.py`, `tests/test_plugin_shell_writes.py`, `tests/test_plugin_guards.py`, `DECISIONS.md`.

**Where it stands:** not finished. Waiting for the round-2 fix check.
