**Their words:** none since the last entry (the reviewer reported).

**What I did:**

- The reviewer found one bug, by reading, and gave two notes:
  - bug (§15): task cue words were kept in `tasks.md` and `state.json` and printed into context unscrubbed, so a token given as a cue would be kept;
  - notes: a one- or two-letter cue matches too widely; `project.md`'s task pointer goes stale when a task rule is deleted by hand.
- Fix round 1: `tags.cues()` now checks each cue with the scrubber, as written and in upper case, before lowering it, and refuses the `task` attribute if anything would be dropped. A regression test covers GitHub, AWS (as written and lowered) and OpenAI fakes, and checks nothing reaches disk. `./test` passed.
- DECISIONS §1 notes the scrub. The spec's Finishing list now holds the two notes, plus the backstop review's three and the guard fix check's three from earlier.
- I started a fresh reviewer for the fix check; it's running.

**Files changed:** the plugin's tags module, the task-rules test, DECISIONS.md, notes/spec.md.

**Where it stands:** waiting for the fix check; then commit, push and CI, and stop for the person's checkpoint.
