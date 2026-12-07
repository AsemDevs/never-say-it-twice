# Install check in a clean profile: the install step

**Their words:**

> do the install check in a clean profile from the spec. basics is pushed as 16f1b40 and ci is green. you are not the writer of this repo, the session slice 3: spec gaps and job 3 is. if something needs a fix, build it as a patch in a scratch clone and leave it in the trials folder. the read tool is blocked in the trials folder, use bash there.

**What I did:**

- I read the handoff and the spec's "Install check in a clean profile" section, and the README's install steps, from the pushed commit `16f1b40`. I didn't touch this working tree: the writer session has the scrubber patch half-applied in it.
- In a new folder under the trials folder, I made two fresh profiles (each its own `CLAUDE_CONFIG_DIR`, nothing copied in) and a reference extract of `solution/` at `16f1b40`.
- I installed from the pushed GitHub repo with both README forms, through the CLI (`claude plugin install never-say-it-twice --marketplace AsemDevs/never-say-it-twice`, and `claude plugin marketplace add` then `claude plugin install never-say-it-twice@never-say-it-twice`). Both cloned over SSH, so the private repo was reachable, and both succeeded.
- Proof, with no model call: both marketplace clones are at `16f1b40`. Both installed copies are identical to the reference `solution/`, apart from Claude Code's own `.in_use` marker. `claude plugin list` shows the plugin enabled at user scope. `claude plugin details` shows its three hooks (UserPromptSubmit, PreToolUse, Stop).
- I didn't try the typed `/plugin …` form inside an interactive session, only the CLI form.
- I didn't start any session. The kept-rule run is waiting for the person's OK.
- An advisor model reviewed the plan before I installed.

**Files changed:** this entry only. The install folders are in the trials folder, outside the repo.

**Where it stands:** install step done, nothing to fix so far. Waiting for the person's OK on the session run (one correction session, then a fresh session).
