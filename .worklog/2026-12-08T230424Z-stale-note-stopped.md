**Their words:**

(none since the last entry; this follows unit A's round 2 fix check)

**What I did:**

- The fix check of unit A (stale note) round 2 said both round-1 findings are fixed, but found 1 bug and 2 notes.
  - Bug: `lessons.prompt_names` misses the person writing the stale folder with a trailing `/`, `./` or `@` ("Docs/feat-blog/ is gone…"), so their own rule is dropped.
  - Notes: a stale file at the project root (`run_tests.py`, no `/`) lets the junk through again; a long prompt naming the path in its middle now drops the person's rule.
- This is the second failed round on the same problem (telling the note's names from the person's own words), so I stopped under the working rule.
- I saved the state, test file included, as stale-note-r2-STOPPED-on-ec7ca03.patch (sha256 a3009018…c1e580) in the stale-note folder of the shared trials folder. Not for landing. Nothing went to slice 3.
- Unit B's fix check is still running.

**Files changed:** this entry. In the trials folder: the stopped patch.

**Where it stands:** blocked. Units A and secrets both wait for the person's call; unit B is in its fix check.
