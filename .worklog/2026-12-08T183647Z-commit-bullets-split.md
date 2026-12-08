**Their words:**

the split of the run on bullets at lines 26 to 28 of CLAUDE.md is not in the memory notes patch. add it, one bullet per situation, same wording otherwise, so each rule can be found on its own. rewrite the patch on main and tell slice 3 the new sha

**What I did:**

- I checked that main is still 53571e9, then split CLAUDE.md's three Commits bullets into 12 sub-bullets in the same scratchpad clone, one rule each, with the wording otherwise the same. The one change: "enforces this" became "enforces the review rules above", since "this" lost its sentence once split.
- **Checks:**
  - the work-log block is untouched (the hunks end before it);
  - `git apply --check` passes on a fresh clone of main;
  - the clone's `./test` passes except the git-hooks check, which a clone without `./setup` always fails.
- I didn't run a separate review of the split; slice 3's landing review covers it.
- I wrote `memory-notes-split-on-53571e9.patch` to the shared trials folder's reminder-fix folder (sha-256 ce743a1f…) and sent it to slice 3 as the replacement, with the person's words.

**Files changed:** this entry. In the scratchpad clone insights: CLAUDE.md. In the shared trials folder: the new patch.

**Where it stands:** the memory unit is with slice 3, to land last, after the kept list.
