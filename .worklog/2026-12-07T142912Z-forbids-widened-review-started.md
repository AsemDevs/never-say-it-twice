**Their words:**

> yes widen forbids, yes keep false hits, fix c in job 3's reminder change, lean to keeping when unsure. add a haiku run per variant from now.

**What I did:**

- I added `avoid` and `rather you didn't` (and `did not`, `not`, `never` after "rather you") to the forbids list. Measured again: 19 of 20 blind keep-outs caught ("no git rebase. ever." still missed), the same 3 how-tos caught by mistake, and no change on the two older sets. I pinned it in the blind-set test and recorded in DECISIONS that those two misses are no longer blind.
- DECISIONS §12 now has the measurement and the person's calls on widening and on keeping the false hits.
- I added the job 1 c fix to job 3's checklist in the spec: the reminder leans to keeping when unsure, and job 1 c reruns 3 times on Haiku after that.
- "A Haiku run per variant from now" went into DECISIONS ("Evals", as the person's call), the evals README's model notes, and job 3's run line in the spec. CLAUDE.md's Evals bullet still says Haiku is only for smoke tests and the pre-hand-in check, so I propose a line for it rather than editing it myself.
- `./test` passed. I started the reviewer on the unit's plugin code and tests; it's running.

**Files changed:** the plugin's nominate module, the forbids blind-set test, DECISIONS.md, the evals README, the spec.

**Where it stands:** waiting for the reviewer; then commit and push, and the CI result.
