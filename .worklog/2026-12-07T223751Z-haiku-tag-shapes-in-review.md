**Their words:**

build one unit in your own clone now, tests first: accept the two malformed tag shapes haiku writes, a why written inside the opening tag before it closes, and the rule text given as a rule attribute. anything else stays refused. both shapes go through the same secret scrub, with a test. the job 4 session's work log entry on haiku fails has the shapes and the run folders. tell the job 4 session you have this one. hand it to slice 3 only after the job 5 session's fix is on main, rebased on it

**What I did:**

- The Stop hook asked for `./test` in this checkout. I declined, because a run here would stamp the slice 3 session's tree, and pointed to the proof clone's passing run.
- Told the job 4 session I have this unit. It replied that its own person had given it the same unit for after the job 5 fix lands, so it won't start until its person confirms. I answered with the person's words to me, and I flag the overlap to the person.
- Read the job 4 session's "haiku-fails-grouped" entry. With two read-only scripts in my scratch folder, I pulled every tag Haiku wrote in the final set's run folders (which the job 4 session pointed me to).
- **Finding:** the three variants that failed on a malformed tag (job 2 c, job 3 d, job 5 b) have a why in the opening tag but no rule text anywhere, in both attempts. Under "anything else stays refused" they stay refused. The two shapes occur in the first attempts of job 1 a and job 3 c, whose retries had already worked.
- Cloned main fresh, at `6fbf78c`. Wrote the tests first, and they failed (8 parser tests, 1 hook test):
  - the two shapes kept, including Haiku's job 3 c tag as written;
  - the cases still refused: no rule text, a labelled rule, two rule texts or whys, unclosed without `rule=`, not at the end, a plain `why=` attribute;
  - a Stop-hook test that keeps secrets in both shapes and finds `[redacted]` in their place, with no secret on disk.
- Widened `tags._TAG` and `parse_every`, added the DECISIONS §4 entry, and updated the module's docstring.
- The scrub test first failed because its two rules read alike once scrubbed, and the second was refused as a repeat. That was the test's fault: I gave the rules different wording.
- Replayed all of Haiku's final-set tags through the old and new parser: only job 1 a's and job 3 c's first attempts change, from refused to kept.
- The clone's `./test` passed all seven checks after a format fix.
- Started a review stand-in. It is still running.

**Files changed:** this entry only, in this checkout. In the scratch clone: `solution/hooks/nsit/tags.py`, `tests/test_plugin_tags.py`, `tests/test_plugin_hooks.py`, `DECISIONS.md`.

**Where it stands:** waiting for the review. The hand-over to slice 3 waits for the job 5 session's fix to land on main, then a rebase.
