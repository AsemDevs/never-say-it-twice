# The no-tag Stop ask: Haiku smoke runs on job 1

**Their words:** "haiku job 1 smoke"

**What I did:**
- **Ran one Haiku smoke run with the plugin** on each of job 1's variants: correction a, b and c, recall e and new file f. They ran from my scratch clone with the Stop-ask patch. Smoke runs are never scored.
- **The keeping held:**
  - Every run kept its rule in session 1, with why and source, on the first try.
  - No no-tag ask fired.
  - New file f's plain session 3 request was not asked.
- **Behaviour:**
  - passed in correction a, b and c and in new file f;
  - recall e failed it: session 2 ran the root test command first although the kept rule was already in its context, which is a recall miss in session 2, not the Stop ask;
  - f is invalid again for its usual harness reason.
- **Told slice 3 the result**; it holds the patch for the person.

**Files changed:** this entry. Outside the repo: a scratch script for Haiku smoke runs, and the run outputs in the shared trials folder.

**Where it stands:** waiting on the person: land or drop the Stop-ask patch.
