# Keep -S: recorded as a known limit

**Their words:** "keep -S, because a plugin that turns itself off on a noisy python loses every job, and a hanging start up file only slows the hooks. record it as a known limit"

**What I did:**
- **Wrote a docs-only patch** in a fresh clone of main at 6e73aa8:
  - a README Known limits bullet: a hanging Python start-up file isn't caught by the launcher check, so each hook runs to its 10 s timeout. It gives the person's reason;
  - a sentence in DECISIONS §17 with the person's call.
- **Sent it to slice 3** (sha256 5155447f…8a35), asking it to route the patch to the README pass if that is where README changes now go.

**Files changed:** this entry. Outside the repo: the docs clone and the patch file.

**Where it stands:** with slice 3. The one-file ask waits after the reminder unit.
