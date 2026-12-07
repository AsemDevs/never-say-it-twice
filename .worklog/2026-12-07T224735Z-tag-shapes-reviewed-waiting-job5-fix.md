**Their words:**

(none since the last entry)

**What I did:**

- The fix-check stand-in found nothing open, from probes:
  - the trailing-whitespace fix holds for every whitespace character;
  - the lookahead lets no earlier tag count;
  - every single-tag hostile input parses in 1–2 ms at 100,000 characters;
  - `./test` passes.
- Its one note: a reply of about 100,000 characters made of thousands of the new shapes takes about 0.6 s, because each tag now scans ahead for a `</nsit>`. The old parser already took 2.4 s on thousands of bare `<nsit add>` starts. Recorded here, not fixed.
- Saved the patch to the trials folder, in a new `haiku-tag-shapes` folder.
- Main is still at `6fbf78c`, so the job 5 session's fix hasn't landed. Asked the job 5 session to tell me when it does.

**Files changed:** this entry only, in this checkout. In the trials folder: `haiku-tag-shapes/haiku-tag-shapes.patch`.

**Where it stands:** reviewed, with nothing open. Waiting for the job 5 session's fix on main; then I rebase, prove the patch on a fresh clone, and hand it to slice 3.
