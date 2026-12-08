**Their words:**

yes fix the tight operator. drop the passphrase half, land the operators only, and keep the passphrase line in the README known limits. no more rounds on this unit after that, hand it to slice 3

**What I did:**

- In the scratch clone, I took out the passphrase code (`_PHRASE_*`, `_PROSE`, `_passphrase_end`) and its tests.
- Fixed the tight operator. An arrow or comparison now drops only a quoted value when it is spaced on both sides. Written tight (`api_key==value`, `password=>value`), the value goes, as on main.
  - The fix check's regression inputs are now tests.
  - I didn't rerun them against the old code first; the fix check had already shown them failing there.
- Kept the pins:
  - rules that only mention the word password keep their text;
  - "Name: description" rules keep their text;
  - a command after a tight `=` is kept.
- Added a `KnownGaps` pin that a passphrase is kept, whole or in part.
- Docs:
  - DECISIONS §15 now records the operator fix, and why the passphrase half was dropped.
  - The README's Known limits line now covers only the passphrase.
  - The spec ticks "Two scrubber gaps" (operator closed, passphrase a known limit), and the README wording nits as moot.
- `./test` passed in the clone after one format fix: a test line was too long.
- Proved the patch on a fresh clone of main at `d7df21f`. It applied cleanly, and `./test` passed all seven checks.
- Saved the patch, its sha256 and a README in the trials folder's `scrub-gaps` folder.
- Sent it to the slice 3 session to land, saying that the final version has had no stand-in review of its own because the person called for no more rounds.

**Files changed:** this entry only, in this checkout. In the scratch clone: `solution/hooks/nsit/scrub.py`, `tests/test_plugin_scrub.py`, `DECISIONS.md`, `README.md`, `notes/spec.md`. In the trials folder: `scrub-gaps/scrub-operators.patch` and `scrub-gaps/README.md`.

**Where it stands:** handed over. The slice 3 session lands it.
