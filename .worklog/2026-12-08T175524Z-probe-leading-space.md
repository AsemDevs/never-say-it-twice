**Their words:**

yes probe leading space

**What I did:**

- Ran the probe: Haiku, four runs, harness smoke, never scored. It used the logging-only stand-in plugin, with an `nsit-rules` skill added.
  - ` /nsit-rules hello`, `/NSIT-RULES hello` and `/Never-Say-It-Twice:nsit-rules hello` ran no skill. No expansion event fired, and Claude said the command wasn't there and read the line as plain text.
  - `/nsit-rules hello` ran it, with the words as `ARGUMENTS: hello`.
  - So the hook's exact match agrees with Claude Code, and the review's note 1 needs no code change.
- Added the result to the unit's DECISIONS entry in the clone. Its `./test` passed, and I rewrote the patch (sha256 e419004c…).

**Files changed:** this entry. In the clone: DECISIONS.md. In the shared trials folder: the probe's `nsit-rules` skill, its logs and the patch.

**Where it stands:** waiting for the comments pass and the README pass to land. Then I rebase, re-record the fixture on that main, rerun `./test` and send the patch to slice 3.
