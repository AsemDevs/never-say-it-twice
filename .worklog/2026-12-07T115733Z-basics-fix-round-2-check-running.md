**Their words:**

yes fix round 2. yes reviewer line. the json key fix goes into the hardening patch itself, the scrubber hardening session adds it now. wait for me to say the patch is updated before you land it.

**What I did:**
- Fix round 2 for Basics:
  - README's Secrets section now names the scrubber's exact secret words and conditions, which I checked against `scrub.py` myself. It lists the gaps: short values and passphrases, other names, JSON-quoted keys, no `=` or `:`, and keys alone in prose. It also notes the `.env.example`-style exemption;
  - `evals/README.md`'s read-fence bullet now says, dated, that the push ask rule was removed.
- The escape, approved: I merged one line into `.claude/agents/reviewer.md`, saying a user-facing claim about the scrubber is checked against its patterns one input shape at a time. Agent definitions load at session start, so reviewers in this session still run on the old text, and the brief repeats the check.
- `./test` passed. A fresh reviewer is checking these three changes. It is still running, and I haven't seen its result.
- The JSON-key fix goes into the hardening patch, made by the other session. I land the patch only after the person says it's updated.

**Files changed:** README.md, evals/README.md, .claude/agents/reviewer.md

**Where it stands:** waiting for the fix check. Then I commit and push Basics and report CI, and the person runs `/checkpoint`. The patch waits for their word.
