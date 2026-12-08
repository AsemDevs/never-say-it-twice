# One-file rule kept for its folder: built in a clone, Haiku runs going

**Their words:** "no ask after retry unit. one more try in the clone, a failing test first: when a rule is kept for one file my words never named, do not ask, keep it for that file's folder and say so in the told line. then two haiku runs each for expiry a, b, c and e and the same table. i decide on landing after the table"

**What I did:**
- The quote refusal's fix check (a fresh general agent) found nothing open, with two notes on reason text only. I sent the patch to slice 3 (sha256 75429710…). Slice 3 replied that it applies on main 3751c87 and that it has asked the person for "land quote refusal" in its own session before a full reviewer pass.
- In a fresh clone of main (3751c87), I applied the quote refusal and only the file-naming helper (`lessons.marked`) from the held single-file ask.
- I wrote `tests/test_plugin_one_file_folder.py` first; it failed 3 of 5, as expected.
- Then the change: a plain rule tagged for one file in a folder, a file the prompt never named, is kept for `folder/**`, and Claude gets one told line saying so, with the way back to the one file. It's told once per rule and once per reply chain after a block. A file at the top, globs, and task, moment, guarded and replace rules are left alone.
- Changes to other tests: I took the held patch's one-line change to the wide-scope test, with its comment updated.
- `./test` in the clone: one unit test fails, `test_plugin_rules_view` Bar. It pins main's prompt note, and the helper adds file-name digests to that note, so its fixture would have to be recorded again if this lands. Otherwise only the clone's git-hooks check fails.
- I started 8 Haiku runs (expiry a, b, c and e, two each).

**Files changed:** this entry. Outside the repo: the scratch clone.

**Where it stands:** waiting for the Haiku runs, then the table. The person decides on landing after it.
