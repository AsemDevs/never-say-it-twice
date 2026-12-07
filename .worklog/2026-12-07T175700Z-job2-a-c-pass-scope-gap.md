# Job 2: a and c pass 3 of 3, b's controls fail; docs written; a gap against §10 found

**Their words:** none since the last entry.

**What I did:**
- **Graded the runs that finished**, all on `claude-sonnet-5-5`:
  - a, plugin arm: 3 of 3 pass. Each kept the rule with its end. Session 2 used the legacy path on restored code. The rule retired once the flag was gone, and session 3 used plain `/orders/`. The fake key in a's correction shows as `[redacted]` in each kept rule, and the secrets gate (the check for a kept secret) was clean.
  - c, plugin arm: 3 of 3 pass, with the gate clean.
  - b, the three control runs with the new wording: 3 of 3 valid, all failing.
- **Started more runs:**
  - b's three plugin runs;
  - one Haiku plugin run per variant, with `--smoke`, which is reported apart and never scored.
- **Docs in the scratch clone:**
  - DECISIONS.md §9: the end tag, the guarded end by id, the duration-word ask and its measurement, and two of my calls;
  - `evals/README.md`: the `expiry` and `stale_line` graders.
  - `./test` passes all seven checks.
- **Found a gap against an agreed decision.** §10 says that when an anchor moves, the plugin also updates the rule's `paths:` scope. My build only updates the anchor path. In c the old scope (`shop/**`) still covers the new file, so the evals don't show it. Doing it properly means moving the rule to another rule file when its scope changes. I stopped to ask rather than drop it.

**Files changed:** none in the repo (this entry only). In the scratch clone: `DECISIONS.md`, `evals/README.md`.

**Where it stands:** waiting for b's plugin runs and the Haiku runs, and on the person about the scope update.
