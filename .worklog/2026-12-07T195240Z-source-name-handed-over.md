**Their words:**

(none since the last entry)

**What I did:**

- The fix-check stand-in reported nothing open. It reproduced a Latin-1 name being kept end to end under four locales, and found nothing job 2 relies on made worse by the decode fix. Its one cosmetic note: under a non-UTF-8 locale, a UTF-8 name is garbled. I put it on the spec's Finishing list rather than change code after the check.
- Main had moved to `5cd7f8e`. I wrote the patch from the clone's diff and proved it on a fresh clone of `5cd7f8e`: `git apply --3way` applied all nine files cleanly, then `./setup`, and `./test` passed all seven checks.
- Put the patch and its README in a new `source-name` folder in the trials folder (sha256 `257730bf…4525`).
- Sent the hand-over to the slice 3 session, with the person's call word for word. The send succeeded, and that session hasn't read it yet.

**Files changed:** this entry only, in this checkout. In the trials folder: `source-name/source-name.patch` and `source-name/README.md`. In the scratch clone: `store.py`, `expiry.py`, `main.py`, three test files, `DECISIONS.md`, `README.md`, `notes/spec.md`.

**Where it stands:** done and handed over. The slice 3 session lands it (reviewer, commit, push, CI).
