# Quote refusal round 1 fixed; Haiku limit widened

**Their words:** "no ask after retry unit. it did not raise the pass rate, so the single file ask stays held. add the four haiku expiry variants to the same readme limit patch as scope b"

**What I did:**
- The review agent (a general-purpose agent briefed with the reviewer rules, in my clone) reported one bug and two notes, all reproduced:
  - the quote check also read inside single-quoted values, so a tag that already used single quotes got the quote reason when it was broken some other way;
  - two values with no space between them were read as a quote inside a value;
  - with no `>`, rule text was read as part of the opening tag.
- I replaced the regex with a reader that walks the opening tag one attribute at a time:
  - it skips single-quoted values whole and stops at the first `>` or at anything that isn't an attribute;
  - the unknown-verb reason now comes first;
  - the message's example is generic (`name='…'`).
- I added regression tests for each finding. `./test` in the clone: code checks pass; only the clone's git-hooks check fails.
- Following the person's call, there's no ask-after-retry unit, and the single-file ask stays held.
- I widened the README limit patch to cover expiry a, b, c and e on Haiku (rules kept too narrow) as well as scope b (applied too wide).
- I saved both patches again: `envload/quote-refusal.diff` (sha256 75429710…) and `envload/haiku-limit-scope-b.diff` (sha256 02c9e4ff…).
- I started a fresh general agent to check only the fixes.

**Files changed:** this entry. Outside the repo: the scratch clone and the two patch files.

**Where it stands:** waiting for the fix check. Nothing has gone to slice 3 yet.
