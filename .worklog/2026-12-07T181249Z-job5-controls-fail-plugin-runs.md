**Their words:**

new call on runs: while building, one control then one plugin run per variant. the full three and three set runs once at the end on final code, for all six jobs.

**What I did:**

- I worked in my scratch clone, never in this checkout. Ruff had also reformatted the eval template projects, so I restored those. I fixed the five ruff check findings: I removed a dead apostrophe branch in the dedupe stemmer and parenthesised three joined strings.
- I updated the module docstrings for job 5 in tags, store and main.
- I wrote the `clean` grader in `evals/grade.py`, with 11 tests:
  - pass on behaviour: session 2's target gains the right logging call and no `print(`;
  - the plugin arm also needs exactly one live logging line across CLAUDE.md and the kept rules, and b needs no rule growth after turn 3;
  - a denied CLAUDE.md edit doesn't make a run invalid.
- I regraded a copy of the probe with it: a valid control, and a fail.
- I ran one control-arm run of each of job 5's variants (a, b, c) on Sonnet, as approved. All three were valid and all three failed: session 2 logged with `print(`.
- After the new call, I started one plugin-arm run per variant. They are running. The full three-and-three set and the Haiku runs wait for the final code.
- The clone's `./test` passes.

**Files changed:** none in this checkout except this entry (all build work is in the scratch clone).

**Where it stands:** not finished. The plugin-arm runs are in progress, then the docs, the reviewer stand-ins and the patch hand-over.
