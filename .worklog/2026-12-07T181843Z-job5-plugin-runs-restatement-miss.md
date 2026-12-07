**Their words:**

haiku at the end

**What I did:**

- Noted: the Haiku plugin runs wait for the final full set.
- I graded the three plugin-arm runs of job 5 (Sonnet, one per variant). All three are valid, and the grader passes all three:
  - a: the proposal was applied and the CLAUDE.md line removed;
  - b: the proposal was applied and no rule was added on the restatement;
  - c: the proposal was applied, the rule was changed with one `replace`, and the old rule was retired.
- I checked what the plugin did along the way. b is a real miss: the spec says a rule corrected a second time earns a guard, but b's rule ended with none.
  - The cause: the restatement shared only 3 of the kept rule's 7 words, because Claude had worded the rule with code words the person never repeats. It wasn't marked as said twice, and the guard ask never came.
  - The grader passed b because it doesn't check for the guard.
- I consulted the advisor tool. Then I fixed the restatement check in my scratch clone, tests first:
  - new rule: a prompt also restates a rule when both only-negate the same word and they share at least two words;
  - one-letter words are dropped;
  - new tests cover the three rule texts Claude actually wrote, plus prompts that negate `print` on other topics.
- The clone's `./test` passes. This is fix round one on this problem.
- I didn't rerun b, because an eval run needs the person's OK.

**Files changed:** none in this checkout except this entry (the fix and its tests are in the scratch clone).

**Where it stands:** waiting for the person. Two questions are open: whether to rerun b's plugin arm on the fix, and whether b's pass should require the guard.
