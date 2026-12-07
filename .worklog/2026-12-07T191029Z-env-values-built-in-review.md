**Their words:**

go on with the .env values unit

**What I did:**

- Froze the handed-over scrubber patch in the scratch clone. Its diff's sha256 matched the handed-over patch's (`0e98944e…475d`), and I staged it, with no commit, so the `.env` unit is its own diff on top.
- Read the spec's Finishing item and the last `.env` version in the trials folder's `env-values/`. I took the design from both by hand, not by applying the old patch, which was against an older base.
- Wrote the table test first (`ENV_TABLE`). Each row is a `.env`, a text, and what must go and what must stay, checked in rule text, in a scope or guard, and in an anchor.
  - Before writing any code, every row only the `.env` pass can catch failed.
  - Every row where a value must not hide a name already held.
- Added file tests (which files are read; a folder and a named pipe are logged by name and never opened; the 1 MB cap; speed) and one end-to-end hook test.
- Built it in `scrub.py` (`use_project` and its helpers) and in one call in `main.py`. *Mine*, beyond the spec's starting design:
  - the dropped-last set also covers every `Authorization` scheme word, the header word and `curl`;
  - a value joined to a longer token takes the token with it. Dropped alone, it left a tail that the `=`/`:` pass no longer judged.
- Updated DECISIONS §15, the README's Secrets sentence and the spec (the item comes out). The clone's `./test` passed all seven checks.
- Started a fresh general-purpose reviewer stand-in, briefed with `reviewer.md`'s rules, on the unit's diff only. It is still running.
- The slice 3 session wrote back: the scrubber patch is queued after job 2, it has rerun `./test` since my slip, and the runs call was already recorded. No reply needed.

**Files changed:** this entry only, in this checkout. In the scratch clone: `scrub.py`, `main.py`, `test_plugin_scrub.py`, `test_plugin_hooks.py`, `DECISIONS.md`, `README.md`, `notes/spec.md`.

**Where it stands:** built, and its tests pass. Waiting for the review stand-in's report. Then the fixes, the proof on a fresh clone of main with the scrubber patch applied first, and the hand-over.
