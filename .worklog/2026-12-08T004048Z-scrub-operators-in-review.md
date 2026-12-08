**Their words:**

(none since the last entry)

**What I did:**

- The finishing session sent the scrubber operator patch (sha 7e4c67c0…): after a secret-sounding name, `:=`, `==`, `=>`, `!=`, `+=`, `?=` and `===` now count as separators. The passphrase half was dropped on the person's call there, and that session's person said no more rounds on the unit. The final version had no review of its own.
- I read its README, checked the sha and applied the patch cleanly on `d7df21f`. `./test` passed and `./check` has no FAIL.
- I started my landing reviewer on it, pointed at one-sided spacing (`password ==value`) as the likely leak against main. It is still running.

**Files changed:** uncommitted: `scrub.py`, `tests/test_plugin_scrub.py`, `DECISIONS.md`, `README.md`, `notes/spec.md`.

**Where it stands:** waiting for the scrubber reviewer. If it finds a bug, the fix goes to the person, since that session's person said no more rounds on this unit.
