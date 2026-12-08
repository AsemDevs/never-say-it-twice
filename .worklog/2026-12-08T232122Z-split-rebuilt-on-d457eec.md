**Their words:** none since the last entry (a message came from slice 3: batch 4 pushed as `d457eec`, with the README trim; CI `check` green, `ci` still running; the README split r2 conflicts in README.md there; the person approved the split, so it lands in the next batch).

**What I did:**
- Rebuilt the README split on `d457eec` in a new scratch clone. All files but README.md applied cleanly. The README conflict was only the What-it-writes section my split condenses, so I took my reviewed README whole. I carried batch 4's two changed lines (old session notes removed after 7 days; digests taken after a secret is cut out) into the full tables in `docs/how-it-works.md`.
- Checked that batch 4's digest change leaves the Known limits scrubber bullet true: DECISIONS says a plain-word secret the scrubber doesn't cut still gets a digest.
- Added the person's chosen cost line under Network and model calls. That put the README at 130 lines, so I folded the example's "this is the file from one of the final eval runs" note into the sentence before the code block, which saved two lines.
- The clone's `./test` and a fresh reviewer, checking only what's new in this rebuild, are running.

**Files changed:** in the scratch clone: `README.md`, `docs/how-it-works.md`, `DECISIONS.md`, `notes/spec.md`, `evals/README.md`, `memory/eval-results.md`, `tests/test_plugin_guards.py` (comment only). In this checkout: this entry.

**Where it stands:** not finished: waiting on the review and `./test`, then the r3 patch and sha go to slice 3.
