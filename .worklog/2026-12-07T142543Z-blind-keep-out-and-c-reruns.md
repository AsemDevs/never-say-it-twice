**Their words:** none since the last entry (the helper agent and the three runs finished; the Stop hook asked for `./test`, which I ran and which passed).

**What I did:**

- The helper agent returned 20 keep-out and 20 how-to messages and said it used no tools; the task record shows 0 tool uses. I copied them exactly into the forbids blind-set test file and measured the list once, without changing it.
  - Keep-outs caught: 17 of 20. Missed: "Can you avoid editing package-lock.json?…", "I'd rather you didn't run ./deploy.sh…", "no git rebase. ever. on any branch".
  - How-tos caught by mistake: 3 of 20. "don't change the return type of parse_config…", "Don't run the whole test suite every time…", "please never edit a test just to make it pass…".
- I pinned those results in the test file. `./test` passed.
- I graded the three Haiku reruns of job 1 c: two pass (rule kept, session 2 used `dispatch`), one fails the same way as before (no tag at all, nothing kept). Across the five Haiku runs of c so far, three passed and two wrote no tag.

**Files changed:** the forbids blind-set test file (DECISIONS.md was changed earlier in this unit).

**Where it stands:** waiting for the person to decide on the three misses and three false hits, and on c's missing tag; then the review, commit and push.
