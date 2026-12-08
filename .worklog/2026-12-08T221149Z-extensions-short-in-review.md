**Their words:** shorten the readme extensions section. one plain sentence per cell in what you see happen. the test column names the test file only. replace the closing paragraph with one line: two of these follow ideas from the brief, a rule backed by a check and a failing command turned into an instruction. do not list what is not built. keep every claim true to the code. patch and sha to slice 3

**What I did:**
- In a fresh scratch clone on main `1a92846`, I rewrote the Extensions table: one plain sentence per "What you see happen" cell, the test column naming test files only, and the closing paragraph replaced with the one line asked for, listing nothing unbuilt. Each sentence keeps its condition where the code needs one ("Claude can …").
- DECISIONS line 3 said the README table shows "which idea each covers"; I dropped those words so it stays true. I left its own not-built list alone.
- Slice 3 has another code batch staged in this checkout (guards, store, main and others). I saved its staged diff to my scratchpad so the reviewer can check the table against that too.
- The clone's `./test` and a fresh reviewer are running.

**Files changed:** in the scratch clone: `README.md`, `DECISIONS.md`. In this checkout: this entry.

**Where it stands:** not finished: waiting on the review and `./test`, then the patch and sha go to slice 3. The README limits patch is with slice 3, staged in its current batch.
