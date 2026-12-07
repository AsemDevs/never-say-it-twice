**Their words:**

(none since the last entry)

**What I did:**

- The last fix-check stand-in reported, reproducing each with probes:
  - the dash-login fix broke something that worked: `curl -u --user\` with the login on the next line (and `-U\`, `-u^`, a backtick) now kept `a:hunter2`, where the version before dropped it;
  - a `-` login holding `=` was still kept;
  - speed was linear, and nothing raised.
- Per the person's call I undid the dash-login fix. I kept a test for the shape it broke, and moved the dash logins (and `--password -Pa55word`) into the pinned known gaps. Updated DECISIONS §15, the README's known limits and the spec's Finishing item in the clone. `./test` in the clone passed all seven checks.
- Main had moved to `d2a4681`. I wrote the patch from the clone's diff and proved it on a fresh clone of `d2a4681`: `git apply --3way` applied every file cleanly, then `./setup`, and `./test` passed all seven checks.
- Put the patch and its README in a new `scrubber-cases` folder in the trials folder. The README has what it does, the person's calls word for word, the known limits and the review history. The patch's sha256 is `0e98944e…475d`.
- Sent the hand-over to the slice 3 session:
  - the patch, its checksum and the proof;
  - that the undo and the doc lines still need the repo's reviewer pass;
  - my earlier `./test` slip in its checkout, asking it to rerun `./test` before its next commit;
  - the person's run call, word for word.
- The send succeeded; that session hasn't read it yet.

**Files changed:** this entry only, in this checkout. In the trials folder: `scrubber-cases/scrubber-cases.patch` and `scrubber-cases/README.md`. In the scratch clone: `scrub.py`, `test_plugin_scrub.py`, `DECISIONS.md`, `README.md`, `notes/spec.md`.

**Where it stands:** done and handed over. Landing it (reviewer, commit, push, CI) is the slice 3 session's job. My next unit is the `.env` values drop, on top of this patch in the same clone.
