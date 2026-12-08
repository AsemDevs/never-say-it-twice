**Their words:**

none since my last entry (the keytool message is copied there). A helper agent reported back.

**What I did:**

- **README line check:** the general agent I started found 9 claims that main's code doesn't support. I checked one of them, the word list's second ask, against main.py, and it holds. I fixed all 9:
  - a broken section pointer;
  - the `CLAUDE.md` edit block starts after the raising turn;
  - the word list gates only the guard ask and the no-parse ask;
  - the missing-guard ask needs forbidding words;
  - background commands are compared when they start;
  - the hooks also use a temp file and read the transcript;
  - a duplicate said again gets the guard ask;
  - a squash merge is asked about only once the branch is deleted;
  - the call 17 pointer.
- I also narrowed two smaller lines: check guards aren't watched after a shell call, and Bash is caught only when it names the folders. I restored main's two-step install form, which the patch had dropped.
- **The README patch:** I wrote it against 6f7dbd6, and `git apply --check` passes on a fresh clone of main. The clone's `./test` passes except the git-hooks check, which a clone without `./setup` always fails. I sent it to slice 3: `readme-pass-on-6f7dbd6.patch` in the shared trials folder's reminder-fix folder, sha-256 8d235b5b…
- **The `-storepass` fix,** in a second scratchpad clone of main 6f7dbd6:
  - From box 3 I took only the 466-line bar (two test files) and its single-dash scrub test.
  - I added a hook test covering the lesson record, the reminder, the stop output, the rule file, `state.json` and the deny.
  - The new tests failed on main as expected, and the 466 lines passed unchanged.
  - I then applied only box 3's single-dash part of `_FLAG`. The new tests pass, the 466 lines are unchanged, and `./test` passes except the git-hooks check.
  - I added a §15 line to DECISIONS.
  - I started a general agent to review the fix on the reviewer rules. It is still running, and I don't know its result.

**Files changed:** this entry. In the scratchpad clones: README.md and DECISIONS.md (README pass); solution/hooks/nsit/scrub.py, tests/test_plugin_scrub.py, tests/test_plugin_lessons.py, the two new 466-line test files and DECISIONS.md (the `-storepass` fix).

**Where it stands:**
- The README patch is with slice 3.
- The `-storepass` fix is in review. Once nothing is open, it goes to slice 3 to wait for the person's word.
