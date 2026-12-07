**Their words:**

(none since the last entry)

**What I did:**

- The review stand-in reported three claims the code contradicts, each reproduced with a probe:
  - the file tables missed the lock files (`.claude/never-say-it-twice/.lock`, and the one beside `sessions/<id>.lessons.json`) and `allowed_runs` in `state.json`;
  - "gone from the whole project" overstated the anchor search, which skips docs, `.claude/`, secret files, symlinks and installed folders;
  - a moved anchor widens the scope rather than moving it.
- Its notes: a lesson blocks later turns of the same session too; the prompt digests also gate ending a guarded rule; and the spec's job 2 checkbox for one control and one plugin run per variant is ticked, though `evals/README.md` has no job 2 or job 4 results.
- Fix round 1: corrected all three in the README, and took the first two notes. The third is for the person.
- The clone's `./test` passed all seven checks.
- Started a fresh fix-check stand-in on the changed lines only. It is still running.

**Files changed:** this entry only, in this checkout. In the scratch clone: `README.md`.

**Where it stands:** waiting for the fix check. This is the unit's one fix round.
