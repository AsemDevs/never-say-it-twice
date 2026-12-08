**Their words:**

yes fix two and land shell block

**What I did:**

- Tests first for the last fix check's two bypasses, which failed:
  - the commit idiom `git commit -m "$(cat <<'EOF' … don't …)" && rm -r …`, quoted and unquoted heredoc, for a path guard and for the plugin's folders;
  - `sed -ri` / `sed -Ei` / `sed -i -E`.

  Three reads were added alongside, and passed.
- The fixes, in `guards.py`:
  - a heredoc start is now found inside `$(…)` too, so its body is taken out;
  - an `i` anywhere in a group of short flags counts as in-place for sed as well as perl.
- I recorded the three notes as known limits in DECISIONS and the README: a `#` comment with an apostrophe, a `read` variable's whole-call hint, and `$'…'` / `'"'"'` quoting.
- `./test` in the scratch clone passed all 7 checks after one formatting fix.
- **Proof:** in a fresh clone of the latest main (`8830c41`, which has the env-leaks fix), the patch applied cleanly. `./test` passed all 7 checks, and `./check` had no FAIL; its one WARN is about older work-log entries.
- I put the patch, its sha256 and a README in the shared trials folder, under shell-block, and handed it to slice 3 by message.

**Files changed:** this entry only, in this checkout. In the shared trials folder: shell-block's patch and README. In the scratch clone: `solution/hooks/nsit/guards.py`, `solution/hooks/nsit/main.py`, `tests/test_plugin_shell_writes.py`, `tests/test_plugin_guards.py`, `DECISIONS.md`, `README.md`.

**Where it stands:** done on my side, handed to slice 3 to land. Next is the widened tag unit.
