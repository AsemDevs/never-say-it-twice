# Reader widening: review found 2 bugs; fixed; fix check running

**Their words:** none since the last entry.

**What I did:**
- **The general-purpose reviewer found 2 bugs and no bypass,** both in the check that decides whether a non-zero code after `&&` looks is the command's. All tests passed (648).
  - The shell's own line about a look it couldn't run (`bash: line 1: tree: command not found`) was credited to the command, which never ran.
  - A look that showed failure-like text and then failed itself (`cat` of a log with `FAILED`, `git diff` showing `3 failed`) had that text credited to the command.
  - Its one note was older behaviour that the widening carries: `! make test` is kept with its inverted code.
- **Fixed both test-first.** I pinned the reviewer's ten cases as nothing, plus two that must still read: they failed first, then passed.
- **The new rule:** the code counts only with a failure line that starts with the command's own program (`make: *** …`) and no line where a look, a shell, git or `which` says it failed.
- `./test` in the clone: all seven checks pass. Haiku's real commands read the same as before the fix.
- **Started one fix check** with a fresh general-purpose agent.

**Files changed:** this entry. In the scratch clone: `lessons.py` and `test_plugin_lessons.py`.

**Where it stands:** waiting on the fix check.
