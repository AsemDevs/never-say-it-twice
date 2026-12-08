**Their words:**

(none since the last entry)

**What I did:**

- The reviewer stand-in found 3 bypasses, 1 bug and 3 notes. It said it reproduced each with probe scripts and edited nothing.
  - a write after a shell keyword (`then mkdir …`, `do rm …`) passed;
  - `find . -delete` / `-exec rm` passed, a regression from main for the plugin's folders;
  - readers that write (`sort -o`, `uniq in out`, `xxd -r`, `tree -o`, sed `w`, awk `print >`) passed, also a regression for the plugin's folders;
  - the bug: `find … -exec cat {} \;` was denied;
  - notes: `git checkout <path>` without `--`, a `<<<` here-string hiding later lines, and edge misreads.
- Fix round 1, tests first. I added 33 cases, which failed, then rewrote the reader's section in `guards.py`:
  - one masking pass for quotes, `$(…)`, backticks and escapes;
  - `(` and `)` split, and keywords are skipped;
  - "tree" writes count on a folder above the guard, the project root or a glob;
  - the readers that write are read for their writes;
  - `find -exec` counts only with a writer;
  - an unknown target counts only when its own text names the folder;
  - `pushd` is followed and here-strings are fixed.

  `_own_files` in `main.py` uses the same write records.
- The tests pass, and `./test` in the clone passes all 7 checks. I updated the DECISIONS bullet.
- I started a fix-check stand-in in the background. It has not reported yet.

**Files changed:** this entry only, in this checkout. In the scratch clone: `solution/hooks/nsit/guards.py`, `solution/hooks/nsit/main.py`, `tests/test_plugin_shell_writes.py`, `tests/test_plugin_guards.py`, `DECISIONS.md`.

**Where it stands:** not finished. Waiting for the fix check.
