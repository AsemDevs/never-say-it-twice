# Comments pass: one false docstring, back for round 1

**Their words:** none since the last entry.

**What I did:**
- The `reviewer`'s landing review of the comments pass found one bug, by reading. A test docstring in tests/test_plugin_dedupe.py now says a pair is "neither a contradiction nor apart", but dedupe.compare returns "apart" for it: the old past-tense text was turned into a false present claim. Its notes: shellwatch.py's "sent whenever it finds a change" is over-absolute; some files still hold dates, "the person's call" or § signs, mostly from the keytool commit; handwritten.py:192 describes a check more narrowly than the code. `./check` was clean and every DECISIONS pointer resolves.
- I took the pass out (the tree is main 53571e9, clean) and sent the findings to the finishing session for round 1.

**Files changed:** this entry.

**Where it stands:** waiting for comments pass round 1 and the kept list command.
