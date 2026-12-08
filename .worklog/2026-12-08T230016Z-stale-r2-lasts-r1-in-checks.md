**Their words:**

(none since the last entry; this follows two stand-in reviews)

**What I did:**

- Unit B (time words): the stand-in review found 3 bugs and 2 notes.
  - Bugs: a dot inside a name (`logger.debug`, "e.g.") split the rule's sentence; a pasted log pushed the rule's sentence past the 60-sentence cap; for a prompt that mentions a secret, the note kept a digest of each part of a passphrase.
  - Notes: no per-sentence cap, and DECISIONS said "2 prompts" for what is 1 prompt recorded twice.
  - Fix round 1, test first (5 failures): sentences end only at `.!?` before a space, `;` or a line break, and "e.g."/"i.e." are masked; the note keeps the first and last 30 sentences, each read to 1,000 characters; no sentences for a secret-mentioning prompt; the wording is fixed.
  - I rechecked the fixture against main's original. Only the new field differs; my first rerun had wrongly compared against the re-recorded fixture. All tests and ruff pass, and a fresh fix check is running.
- Unit A (stale note): round 1's fix check found 1 bug (a missing npm script or make target's bare name, `lint`, matched inside `eslint` and dropped real rules) and 1 bypass (a same-named file or a long prompt counted as the person naming the stale path).
  - Fix round 2, test first (3 failures): the gone name counts only when it holds a `/`, and the person counts as naming it only when the prompt writes the whole name.
  - All 1295 tests and lint pass. A fresh fix check is running. If it fails, I stop and report.
- The secrets unit stays stopped, waiting on the person's choice.

**Files changed:** this entry. In the trials clones: stale-note (main.py, tests/test_plugin_stale_note.py, DECISIONS.md) and lasts (main.py, tests/test_plugin_end_ask.py, DECISIONS.md). In the scratchpad: the fixture check script.

**Where it stands:** not finished. Two fix checks are running, and the secrets unit is blocked on the person.
