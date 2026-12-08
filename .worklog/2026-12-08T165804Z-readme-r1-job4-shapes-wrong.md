# README r1: job 4 shapes still wrong, back for round 2

**Their words:** none since the last entry.

**What I did:**
- The `reviewer`'s fix check of README pass r1 found fix 1 (the launcher line) correct and the Extensions tests all real. But the rewritten job 4 shapes carry three false claims, each pinned by an existing test: a tail after `&&` looks is said to be read and isn't; "a `;` chain with a quote teaches nothing" is false for pairs; shapes the code reads were dropped (`| tail -N; echo "exit=$?"`, looks before a pair). Its note: §17 still records the person's keep -S call on the "only slows the hooks" premise.
- I took the patch out (the tree is main 03ba7ff, clean) and sent the findings to the job 5 session for round 2 of 2, suggesting a general claim with examples taken from the tests instead of a full list.

**Files changed:** this entry.

**Where it stands:** waiting for README round 2. Still open with the person: keep or drop -S, and whether the results patch lands.
