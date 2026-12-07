**Their words:**

(none since the last entry)

**What I did:**

- The last fix-check stand-in confirmed every round 3 line against the code, except one sentence on the lock row: the stale-line check doesn't create `.lock` in a clean project (`set_stale` returns early when there are no stale lines and no `state.json`). Per the person's call, I dropped that sentence, with no round 4.
- Its two notes, both left as they are:
  - the lock row's list leaves out `set_guard`;
  - a README with no `.md` extension is searched like code.
- The clone's `./test` passed all seven checks.
- Saved the patch in a new `readme-jobs-2-4` folder in the trials folder (`README.md` and `notes/spec.md`, built on `5cd7f8e`). It is saved, not proven or handed over.
- Main is now at `56551c0` with the `.env` patch and two scrubber test fixes, but job 5 hasn't landed. Per the person, the proof waits for job 5.

**Files changed:** this entry only, in this checkout. In the trials folder: `readme-jobs-2-4/readme-jobs-2-4.patch`. In the scratch clone: `README.md`.

**Where it stands:** reviewed, with nothing open. Waiting for job 5 to land; then I prove the patch on a fresh clone of main (rebasing if job 5's README edits conflict) and hand it over.
