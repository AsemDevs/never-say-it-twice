**Their words:**

none (the review agent reported back)

**What I did:**

- **The review:** the general agent I started checked the memory unit on the reviewer rules and reported nothing open. It said every claim is true of the repo, every link resolves, no rule was lost, and the work-log block is unchanged. It gave three notes.
- **I fixed two of them:**
  - DECISIONS now marks the ask-first line as the person's and only its reason as *mine*;
  - traps.md now says the untested-stop hook fires while the tree differs from the last tested tree, even after a turn that changed nothing.
- **Its third note I left as is:** `evals/CLAUDE.md` doesn't load when a run starts through Bash. The ask-first line stays in the top CLAUDE.md for that reason.
- **The patch:** `memory-notes-on-53571e9.patch` in the shared trials folder's reminder-fix folder (sha-256 5d603494…). It applies on main as it stands. The clone's `./test` passes except the git-hooks check, which a clone without `./setup` always fails.
- I sent it to slice 3, to land last, after the kept list, with the person's words.

**Files changed:** this entry. In the scratchpad clone insights: DECISIONS.md, memory/traps.md. In the shared trials folder: the patch.

**Where it stands:** the memory unit is with slice 3, to land last. I'll report CI when slice 3 says the pass-rule line and this unit have landed.
