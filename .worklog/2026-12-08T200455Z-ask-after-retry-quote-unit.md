# Ask after retry on Haiku; quote refusal unit in review

**Their words:** "ask after retry, in the clone. the ask goes out once per rule and never again in the same reply chain, with a test that a second stop does not ask again. then two haiku runs each for expiry a, b, c and e and show the same table. land quote refusal as its own unit to slice 3. haiku limit scope b, and the pointer wording stays out of main"

**What I did:**
- In the Haiku scratch clone, the single-file ask can now follow a block too. A rule kept on the retry after a refused tag gets it. It goes out once per rule; after a block, only while this reply chain has had no single-file ask yet. The asked ids are kept in the turn's note.
- I added a test: a refused tag, then the retry gets the ask, then a second stop (the same rule again, or another single-file rule) gets none. I checked that it fails without the change and passes with it. `./test` in the clone: code checks pass; only the clone's git-hooks check fails.
- I took the pointer wording back out of the clone.
- I ran 8 Haiku runs (expiry a, b, c and e, two each). The ask fired in 6 of 8, against 1 of 8 before. Haiku widened the rule to `shop/**` in 3 of those 6. Behaviour passed in 3 of 8, and kept in 7 of 8.
- Quote refusal unit: in a fresh clone of main (68ee42d), I applied the refusal, limited its check to the opening tag, and added tests. `./test`: code checks pass. I saved the patch to the shared trials folder (`envload/quote-refusal.diff`, sha256 4e1371e4…).
- I added a README known limit for scope b on Haiku and saved it as its own patch (`envload/haiku-limit-scope-b.diff`, sha256 e43155ed…).
- I started a general-purpose agent to review the quote refusal in my clone, briefed with the reviewer rules. Nothing has gone to slice 3 yet.

**Files changed:** this entry. Outside the repo: the scratch clones and two patch files in the shared trials folder.

**Where it stands:** waiting for the quote refusal's review. If nothing is open, both patches go to slice 3.
