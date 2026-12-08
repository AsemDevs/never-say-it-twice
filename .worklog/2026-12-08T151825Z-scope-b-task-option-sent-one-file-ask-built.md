# Scope b task option sent to slice 3; one-file ask built

**Their words:** "yes fix scope b now: add the task option to the wide scope ask, test first, then 3 sonnet runs of scope b and 3 of each scope variant where that ask fires. patch to slice 3, on top of the reminder unit. then build the single file ask as its own patch and hold it for after the final set"

**What I did:**
- **Asked slice 3 for the reminder unit's patch.** It hasn't arrived, so I built on main at 3cfe8ce, which slice 3 agreed to.
- **Set the Python check aside in my clone;** v3 is safe in its patch file with slice 3.
- **Scope b fix:**
  - wrote a test first (it failed);
  - added the task option to the wide-scope ask, before the whole-folder answer, and a DECISIONS line;
  - the clone's `./test` passed.
- **Runs:** in the full set's runs, the ask fired only in scope b and c, so I ran 3 Sonnet plugin runs of each from a clone of main with the patch.
  - Scope b: 3/3 pass. The ask fired in run 1, which answered with a task replace; runs 2 and 3 passed without it.
  - Scope c: 3/3 pass; the ask never fired.
- **A general agent reviewed the patch** and found nothing open, with three notes.
- **Sent the patch to slice 3** (sha256 1bb18843…960e) with the runs and notes.
- **Built the one-file ask, tests first:**
  - 9 new tests failed, then passed;
  - code in main.py, nominate.py, and a `marked` helper in lessons.py that checks word digests only;
  - a DECISIONS line.
  - It is held for after the final set: no review or runs yet. The clone's `./test` is running.

**Files changed:** this entry. Outside the repo: the scratch clones, the scope b patch file, and the run results.

**Where it stands:** scope b is with slice 3. The one-file ask waits for `./test`, then gets its own review, then is held.
