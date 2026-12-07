# Reader widening built test-first; in review

**Their words:**
> yes build the reader widening now in your own clone, tests first. only the four shapes, only the reader and its tests, and keep every shape that must still read as nothing pinned with a test. if it needs main.py stop and tell me, the job 5 session is in that file. then show three haiku runs of job4 failure b from your clone and hand it to slice 3. compact first if you need to

**What I did:**
- **Cloned main fresh** (`6fbf78c`) into a new scratch clone and ran `./setup`.
- **Wrote the tests first** in `tests/test_plugin_lessons.py`:
  - one table of the four new shapes, taken from Haiku's own commands;
  - one table of 28 shapes that must still read as nothing: a non-zero code after `&&` looks with no failure line or with only a look's error, `cd`/build/`source`/`[` before `&&`, looks only, a lone version check, a command before a pair, quotes before a pair, and PIPESTATUS without tail, with index 1, with no line, empty under zsh, with two lines, not last, after `head`, after a cd, with another variable, or with the call failing.
  - They ran red: 17 failures.
- **Changed only `solution/hooks/nsit/lessons.py`:**
  - a version check counts as a look;
  - `&&`-joined looks are accepted before the command and in the parts before it, with a non-zero code trusted only with a failure line no look prints;
  - look-only parts may come before an exit-echo pair;
  - `${PIPESTATUS[0]}` after a tail is read as the command's own code.
- **No change to `main.py` was needed.**
- **Results:** the reader tests pass (62), and the full `./test` in the clone passes all seven checks.
- **Fed Haiku's real commands from the four job 4 b runs to the new reader.** Every session-1 turn now reads both the failure and the command that worked. Calls using `${PIPESTATUS[0]}` still fail on this machine, because its shell is zsh, where that is a bad-substitution error; a failed call gets no output to read.
- **Started a general-purpose reviewer** under `reviewer.md`, read-only, writing no mark file.

**Files changed:** this entry. In the scratch clone: `lessons.py` and `test_plugin_lessons.py`.

**Where it stands:** waiting on the review. Then the three Haiku runs and the hand-over.
