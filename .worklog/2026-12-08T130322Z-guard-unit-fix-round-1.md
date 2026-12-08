**Their words:**

(none since the last entry)

**What I did:**

- The review stand-in on the guard unit (a general-purpose agent, in my clone only) reported one bug and one note. It said all 1107 tests passed.
  - Bug: a guard list starting with `Bash(…)`, such as `Bash(npm publish *), Bash(yarn publish *)`, was kept as one pattern that blocked nothing, with nothing said. Main did this too, but the unit's DECISIONS bullet promised to tell it back.
  - Note: `Edit(/.)`, like `Edit(.)` on main, was kept as `./**`, which matches no file.
- Fix round 1: tests first, which failed (8 failures, 1 error). Then the list split now runs before the Bash branch, and `.` reads as the whole project, which is refused and told back. DECISIONS.md is updated.
- `./test` in the clone passes six of seven checks (git hooks can't be on there). The patch is guard-forms-r1.patch in the shared trials folder, sha256 `39a12245…`.
- I started a fix-check stand-in on the two fixes only. It is running.

**Files changed:** this entry. In the scratch clone: guards.py, test_plugin_guards.py, DECISIONS.md. In the shared trials folder: guard-forms-r1.patch.

**Where it stands:** not finished. Waiting for the fix check.
