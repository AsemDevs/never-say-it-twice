**Their words:** none since the last entry.

**What I did:**
- Slice 3 told me the person's call on the example-rule blocker: reword the claim, with no eval-run claim. It also gave a new results line for the README, and a new landing order:
  1. tidy;
  2. requirements;
  3. job 4's env-prefix fix;
  4. a rebuilt results patch, last.
- I checked the two new wordings against the records, and both hold:
  - every scored variant in the final set passes;
  - every control on a current template failed, and the only passing ones are marked superseded;
  - the results anchor resolves.
- I told slice 3, and asked it to keep the Results heading when cleanup rebuilds the results patch.

**Files changed:** this entry.

**Where it stands:** no blockers open, once the reworded line lands. Waiting for:
- job 4's env-prefix patch;
- the rebuilt results patch;
- slice 3's last sha, for the final pass that checks what landed matches.
