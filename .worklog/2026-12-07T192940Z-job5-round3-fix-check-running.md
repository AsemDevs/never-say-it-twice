**Their words:**

round 3 on 3 only: a negation in my words or in claude's rule text means it is never a copy. A: no more rounds, list the fence cases as known limits. C: undo round 2's change, it broke an edit that worked, and list the first C as a known limit. yes those limits. one fix check on 3 and the undo, then docs and hand over

**What I did:**

- In my scratch clone, test first:
  - 3: against a hand-written line, a negation in the person's words or in Claude's rule text that the line lacks (or one in the line that neither has) now makes it a change, never a copy. "Stop logging with print()" and "Quit logging via print()" are kept now.
  - C: I undid round 2's change, so a rule takes the line's one proposal again, and added a test that the turn that raised it may edit that line.
- One older test changed, by the person's call: "Run tests with make test, not npm test" against the line "Run the tests with make test." is now a change, not a copy. The test's copy case now uses a wording with no negation.
- The clone's `./test` passes.
- I started the one fix check, a read-only agent, on 3 and the undo.
- For the docs, as Known limits: the fence cases from A, the Edit-form "ignore the line above" and `<pre>`, the Write limit, the first C, and the true copy opening "No, …"; D on the Finishing list.

**Files changed:** none in this checkout except this entry (the changes are in the scratch clone).

**Where it stands:** waiting for the fix check; then the job 5 docs and the hand-over.
