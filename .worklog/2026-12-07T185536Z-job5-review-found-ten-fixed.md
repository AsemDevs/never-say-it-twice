**Their words:**

(none since the last entry; the review workflow finished)

**What I did:**

- **The review:** the workflow ran 19 agents (5 reviewers and 14 skeptics) and confirmed 12 findings. Three of them share one cause, so there were 10 distinct problems. The skeptics refuted 2 more: a lower-case `claude.md` path, and `replace` naming any rule.
- **The fixes:** I fixed all 10 in my scratch clone, one fix round, each test first:
  1. Edits across a pending line's edge got past the proposal deny. Now the edit is simulated, and it is denied when the line has fewer copies afterwards.
  2. A reused proposal stayed tied to a retired rule and an old turn. Now it names the new rule and turn and keeps every live rule against the line; a reject ends them all.
  3. "Don't log with print()" negated `log`. Now the negation passes "with", "using", "via" or "through" on to the word after it.
  4. A different rule read as a contradiction was lost. Now an `apart="rN"` tag keeps it, and the refusal offers that.
  5. A refused guard for a rule said twice was only logged. Now Claude is told, together with the ask.
  6. A word-for-word copy didn't count as said twice. Now it names the rule it copies.
  7. A one-character check passed. Now a check must be words the rule only rules out.
  8. The grader passed the plugin arm with nothing kept. Now the one live line must be a kept rule.
  9. The plugin's own check-guard denial made a run invalid. Now the grader tells the plugin's denials apart.
  10. The topic missed `get_logger`. Now it includes it.
- **One older test changed:** a word-for-word duplicate in a nominated turn now asks for a guard, by design.
- **Checks:**
  - the clone's `./test` passes;
  - I regraded the six build-time runs with the fixed grader: the three plugin runs still pass, and the three controls still fail.
- **The fix check:** I started one fix check, a single read-only skeptic on the ten fixes only.

**Files changed:** none in this checkout except this entry (all fixes are in the scratch clone).

**Where it stands:** waiting for the fix check. Then the job 5 docs, the patch, its README and checksum, and the fresh-clone proof.
