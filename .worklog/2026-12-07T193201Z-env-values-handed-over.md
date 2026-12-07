**Their words:**

(none since the last entry)

**What I did:**

- The fix-check stand-in reported nothing open. A 4,000-case fuzz found nothing kept with a `.env` that isn't kept without one. It gave three notes:
  - an unrelated word next to a `[redacted]` can go when the text also holds a value whole, and `admin_password` is cut with `DB_PASSWORD=admin`;
  - a value cut twice keeps its middle;
  - it is slow on long text with many values and redactions (9 s on 770 KB).
- I pinned the first two in tests and recorded all three in DECISIONS §15. No code change.
- Main had moved to `75f1a19`. The scrubber cases patch has landed there, and `is_secret_file` now reads names in any case. I rebuilt the patch on a fresh clone of that main:
  - one line makes the `.env` file listing case-blind too, with a test row that failed first;
  - one DECISIONS line records it;
  - `./test` passed all seven checks.
- I proved the final patch on another fresh clone of `75f1a19`: `git apply --3way` applied every file cleanly, then `./setup`, and `./test` passed all seven checks.
- Put the patch and its README in a new `env-values-drop` folder in the trials folder (sha256 `bc8b52ef…0b18`).
- Sent the hand-over to the slice 3 session. The send succeeded, and that session hasn't read it yet.

**Files changed:** this entry only, in this checkout. In the trials folder: `env-values-drop/env-values.patch` and `env-values-drop/README.md`. In scratch clones: `scrub.py`, `main.py`, `test_plugin_scrub.py`, `test_plugin_hooks.py`, `DECISIONS.md`, `README.md`, `notes/spec.md`.

**Where it stands:** done and handed over. The slice 3 session lands it (reviewer, commit, push, CI). Two calls on `.env` wording are open with the person; neither blocks landing.
