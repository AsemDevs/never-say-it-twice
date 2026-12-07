**Their words:**

yes round 2 with a fix check. yes finishing D. for 3 do not chase wordings: when my message has a negation the line lacks, or the other way round, never refuse it as a copy, treat it as a change

**What I did:**

- I did the second fix round in my scratch clone, each fix test first (the new tests failed before the fix):
  - 3, by the person's call: against a hand-written line, a negation in the person's words that the line lacks, or the other way round, is a change, never a copy; the rule is kept and the remove proposal is raised;
  - A: an edit is also denied when its old text overlaps the pending line, edit by edit, and only copies of the line outside fenced code and HTML comments count; a Write adding prose elsewhere stays a known limit;
  - B: a check may also name what the person's own quoted words rule out, so a rule in positive words can still take `check="print("`;
  - C: a rule never takes over a stale line's proposal.
- One older test changed: it pinned the fields of a kept rule's lookup, which now also carry the person's words.
- The clone's `./test` passes (757 tests and the other checks).
- I started the one fix check, a read-only agent, on these four fixes only.
- D goes on the spec's Finishing list with the job 5 docs (not written yet).

**Files changed:** none in this checkout except this entry (all fixes are in the scratch clone).

**Where it stands:** waiting for the fix check. If any of the four is still open, I stop and report (the two-round rule).
