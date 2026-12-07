**Their words:**

yes secrets approach, keep that section short and promise nothing exact. the two new gaps do not go into this patch. list them under known limits and put them in the spec's finishing list, a fresh session closes them later.

**What I did:**
- I rewrote the README's Secrets section as two short paragraphs. They say what kinds of thing the scrubber looks for, that it can't promise to catch every secret and drops some harmless values, and point to DECISIONS §15. No exact conditions.
- I added the two gaps (a secret after `:=`, `==` or `=>`, and a passphrase losing only its first word) to the README's Known limits. I also added them as the first item of the spec's Finishing list, for a fresh session to close later. They don't go into the hardening patch.
- `./test` passed. A fresh reviewer is checking these three changes. It is still running, and I haven't seen its result.

**Files changed:** README.md, notes/spec.md

**Where it stands:** waiting for the fix check. Then I commit and push Basics and report CI.
