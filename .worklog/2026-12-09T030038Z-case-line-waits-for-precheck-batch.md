**Their words:**

no shellwrite fix, the case gap is a known limit in the pre-check limits batch. once that lands, check if your decisions case line is still wrong and only then send a one line fix. no partial clone line

**What I did:**
- Took the calls: no shellwrite case fix, since the gap is a known limit in the pre-check limits batch; no reviewer.md line for the partial-clone miss.
- Asked slice 3 to message me with the sha when the pre-check limits batch is pushed. I quoted the person's words and named the DECISIONS line: the "Letter case on a Mac" bullet says the Bash side of the own-folder check compares as before, but on 64f9ecb it ignores case.

**Files changed:** this entry.

**Where it stands:** waiting for the pre-check limits batch to land. Then I check that DECISIONS line on main, and only if it's still wrong, send slice 3 a one-line fix.
