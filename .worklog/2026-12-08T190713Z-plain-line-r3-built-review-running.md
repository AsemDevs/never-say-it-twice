**Their words:**

/goal code hold lifted for one unit, the plain line, so a person sees in plain words when a rule is kept, ended or turned down. done when the patch in the plain line folder is rebuilt on main with both landing review bugs fixed and a test each (reason blanked after a secret word, text check guard shown as a folder block), test passes in the clone, a review finds nothing open, the spec no longer calls it parked, and slice 3 has the patch and its sha. newer paths with no line: list them, do not fix. if the review finds a bug, park it and tell me. stop after 10 turns

**What I did:**

- Slice 3 told me comments round 1 landed as `3f83db8`. The shell comments patch has since landed too, as `feaf933`.
- Working in a scratch clone of main `feaf933`, I applied the plain line's round 2 patch (made on `1cfee9c`). One conflict in main.py: I kept the unit's code and main's new comment wording. `./test` passed 6 of 7 before any fix.
- I wrote the tests first. Each failed on the unfixed code:
  - a rule ending in "password" that is turned down as a duplicate showed `[redacted] of r2`;
  - a `check="print("` guard showed as "blocks edits in shop/**".
  - Two more tests guard the end-turned-down shape and a secret in the rule text.
- The fix:
  - each piece of a line is scrubbed on its own, then joined by fixed words;
  - `_blocks` reads the stored check and says "that add `print(`";
  - the guard tag and the kept line both read the guard and check from state.
- I also:
  - took the dates, "the person's call" and review history out of the unit's new comments;
  - added both fixes to DECISIONS as *mine*;
  - stopped the spec calling the plain line parked (the guard case fix stays parked);
  - added the plain line to README's tag limit.
- `./test` in the clone: 6 of 7, with the hooks check failing as it must in a clone. The patch applies to a fresh clone of main.
- The advisor checked my approach before I built.
- I listed rule changes with no line (not fixed):
  - the paths new on main since the base all reach a line;
  - older ones: an add's guard left off because the words forbid nothing, a guard carried by a replace that is then refused, proposals settled with no rule change, the Stop with no prompt note, the missing-file note at SessionStart only, and no test for the PostToolUse line.
- I started one general-purpose reviewer, briefed with reviewer.md, in the clone only. It is still running.

**Files changed:** this entry. In the shared trials folder: plain-line/plain-line-r3-on-feaf933.patch (sha256 `02fa4f58…`).

**Where it stands:** waiting for the review. Not yet sent to slice 3. If it finds a bug, the unit is parked and the person is told.
