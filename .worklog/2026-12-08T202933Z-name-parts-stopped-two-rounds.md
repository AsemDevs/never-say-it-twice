**Their words:**

(none since the last entry; this follows the round 2 fix check's report)

**What I did:**

- The round 2 fix check (a fresh stand-in) said the earlier leak shapes are closed, but found 1 bug in the same leak class: a trailing `*` keeps a secret main dropped (`auth:hunter*`, `cookie:letmein**`, `session:sunshine*`). It added 2 notes. First, a `::` path with call arguments makes the named-value pass quadratic on a long run with no spaces (`"auth::a(" * 20000`). Second, the DECISIONS text says "after `: `" where the code takes any spaces or tabs, and "unquoted" arguments, though quoted ones were never dropped after a path.
- This is the second failed round on the same problem (a secret kept through the end of a code shape), so I stopped under the working rule and didn't start a third round. Nothing was sent to slice 3.
- I saved the stopped state as name-parts-r2-STOPPED-on-3751c87.patch in the name-parts folder of the shared trials folder (sha256 c6bdc3cd…33ce2d), so the work isn't lost. It isn't for landing.

**Files changed:** this entry. In the trials folder: the stopped patch. The clone has the uncommitted round 2 state.

**Where it stands:** blocked: two failed rounds, so I'm waiting for the person to choose another round with a narrower shape, pin instead, or park.
