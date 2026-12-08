**Their words:**

A narrow storepass, one fix round then park as before. results only for scope c until job 4 sends the new count. yes limits out

**What I did:**

- **Narrow storepass,** in a fresh scratchpad clone of main 03ba7ff:
  - I added the 466-line bar from box 3.
  - Tests first:
    - keytool's six password flags in any case, quoted values, and `-new`/`-NEW`/`-New` in a keytool command;
    - a stays-whole list of the lines the wider try cut (`Xvfb -auth`, `tmux -session`, `isql -dsn`, PowerShell's `-Credential` and `-CimSession`, `-bypass`, `-nopass` and others);
    - a hook test where Claude copies the reminder's `[redacted]` form, so a lesson really forms.

    The new tests failed on main as expected; the stays-whole list and the 466 lines passed.
  - The fix reads single-dash flags only for keytool's names, plus `-new` in a command that runs keytool, with the keytool check made once per text.
  - The tests pass, the 466 lines and the stays-whole list are unchanged, and `./test` passes except the git-hooks check, which a clone without `./setup` always fails. I split one test line for the formatter.
  - The DECISIONS §15 line and its known limits are in: other single-dash secret flags (PowerShell `-Password (ConvertTo-SecureString …)`), and the guard holding `[redacted]`.
  - I started a general agent to review it on the reviewer rules. It is still running, and I don't know its result.
- **"yes limits out":** `TMPDIR` and secret c stay out of the README, as the pass already has them.
- **README round 2:** slice 3 said the spec fix landed as 52fa66c. I rebased round 2 onto it with a three-way apply; it applied cleanly, and the spec fix's new lines agree with the README. `git apply --check` passes on a fresh clone, and the clone's `./test` passes except the git-hooks check. I sent slice 3 `readme-pass-r2-on-52fa66c.patch` (the shared trials folder's reminder-fix folder, sha-256 9dd0518b…).
- **Results:**
  - The job 4 session sent the scope c totals: 7 of 12 on 6f7dbd6 against 11 of 12 on 6e73aa8.
  - It also relayed the person's call on scope c: "leave it … record scope c as 7 of 12 against 11 of 12 before, as pointing at the unit, not proven". That supersedes "results only … until job 4 sends the new count".
  - I drafted the results table for "How it was tested" in the round 2 clone, using job 4's corrected causes and that wording. It is saved as a draft diff in the scratchpad, not sent: it waits for round 2 to land.

**Files changed:** this entry. In scratchpad clones: the storepass clone (solution/hooks/nsit/scrub.py, tests/test_plugin_scrub.py, tests/test_plugin_lessons.py, DECISIONS.md, the two 466-line test files); the readme-r2 clone (round 2, then the results draft in README.md). In the shared trials folder: the round 2 patch.

**Where it stands:**
- The narrow storepass fix is in review; if it finds a bypass still open after one fix round, it parks.
- README round 2 is with slice 3.
- The results patch waits for round 2 to land.
