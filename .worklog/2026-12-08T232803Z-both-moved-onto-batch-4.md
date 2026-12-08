**Their words:** none since the last entry.

**What I did:**

- Slice 3 told me batch 4 is pushed as `d457eec`, with the scanner refactor and the run.sh timer, and asked for the fixed pre-check and anchor patches on that sha.
- Both still wait for the person's calls, but they need to sit on `d457eec` either way, so I moved them there with no change in content:
  - Anchor clone (`an2`): it moved cleanly.
  - Pre-check clone (`pc2`): I dropped my local copy of the refactor, since batch 4 holds it, and re-applied round 2. The README conflicted with batch 4's trimmed limits list; I kept batch 4's list and changed only its "Guards catch slips" line. ownfiles.py matches the reviewed version byte for byte.
- `./test` passes 6 of 7 in both clones (only "git hooks are on", which can't pass in a clone).
- I sent nothing: the pre-check's round 2 check found two open findings, and the anchor fix's check found an older fetch path. Both wait on the person.

**Files changed:** this entry. Outside the repo: the two scratch clones.

**Where it stands:** waiting for the person's calls on the pre-check (round 3 or park), the anchor fix (guard all git calls, or anchor only) and the "fetch" reviewer line.
