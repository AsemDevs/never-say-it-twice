**Their words:**

> one check on the new forbids list before the review: it is a second word list, so measure it like the first. on the blind set, how many keep-out corrections does it catch, and how many how-to ones does it catch by mistake? if it misses real keep-outs job 6 stops blocking, so tell me the numbers.

**What I did:**

- Neither blind set (the held-out 30 and the fresh 80) marks keep-outs, so I labelled their corrections myself, after the list was written and before running it. The labels: keep-out (the words forbid changing named files or places, or running a named command), command swap ("use X, not Y", borderline, counted apart) and how-to.
- I added a test file that holds the labels and pins the result, with a `report` mode that prints the counts.
- Results:
  - fresh set: keep-outs caught 7 of 7; command swaps 0 of 4; how-tos caught by mistake 0 of 29; tasks 0 of 40.
  - held-out set: no keep-outs in it; command swaps 0 of 2; how-tos 0 of 13; tasks 0 of 15.
- Caveat I gave: 7 keep-outs is a small sample and not fully blind. Several phrase shapes are close to ones the list holds, and two of its phrases come from the nomination list, which was tuned on the fresh set's dev half.
- The six Haiku reruns finished, and I graded them. Job 6 a, b and c pass with `Edit(shop/platform/**)`. Job 1 a and b pass now. Job 1 c fails: the reminder fired, but Haiku wrote no tag at all ("for that one"), so nothing was kept. It passed in the first Haiku batch, and the guard change doesn't touch that path.
- `./test` passed. No reviewer has run yet.

**Files changed:** the new blind-set test for the forbids list (plus the earlier changes from this unit, still uncommitted).

**Where it stands:** waiting for the person: whether to write a fresh blind keep-out set first, and what to do about job 1 c's missing tag; then the review.
