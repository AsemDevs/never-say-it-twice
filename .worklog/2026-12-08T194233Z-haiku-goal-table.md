# Haiku goal: the table

**Their words:** none since the last entry. Step 2's background runs finished.

**What I did:**
- Step 2's 4 Haiku runs finished: scope b and expiry a, two each, with all three changes.
- I made one table from the clone's own grader (unchanged), with the scope read from each run's rule files.
- Expiry a run 1 is the one run where the single-file ask fired on a first try. Haiku answered by widening the rule to `shop/**`, and both checks passed.
- Scope b, across both runs, didn't improve:
  - run 2 had the new pointer sentence in its project rules and still used `to_minor()` in the analytics file;
  - run 1 kept no rule. Its first tag had an empty `moment` and was refused, and its retry wasn't kept. I didn't look into why.
- Overall:
  - the quote refusal does its job;
  - the single-file ask works when it fires, but it rarely fires on Haiku, because Haiku's first tag is usually refused (mostly "the why is inside the opening tag") and the ask never follows a refused tag;
  - the pointer wording didn't help scope b.
- I sent nothing to slice 3 and changed no test or grader. The clone's changes stay in the scratch folder.

**Files changed:** this entry. In the scratch clone: the one-file ask patch, tags.py and store.py.

**Where it stands:** done: the table is in my reply. 12 Haiku runs in all, within the two each per step.
