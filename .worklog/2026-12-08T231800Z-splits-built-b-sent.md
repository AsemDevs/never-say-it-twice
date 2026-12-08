**Their words:**

split secrets. split stale note. land B on its own once its check has nothing open

**What I did:**

- Unit B (time words): the round 2 fix check reported nothing open. It said the person's case still gets no ask and real lasting rules ask. 3 notes: a list lead-in without a colon still loses the ask, some task prompts still ask as before, and the vs. test passes by a tie.
  - I wrote lasts-about-rule-on-ec7ca03.patch (sha256 393dcd6a…a9635f) in the lasts-about-rule folder of the shared trials folder and sent it to slice 3 to land on its own, with the person's words, the fixture note and the checks.
- Secrets split, in a fresh clone of main ec7ca03:
  - Tests first (7 failures on main), then only the two reviewed changes: the URL user part (with the `?#,` stop) and the spaced `=` after a capitals name.
  - DECISIONS §15 records them, and parks the `-p` part with its leaks listed as known limits.
  - All 1291 tests and ruff pass. A stand-in review is running.
- Stale-note split, in a fresh clone of ec7ca03:
  - Tests first (4 failures on main): the four handwritten assertions with the new sentence. Then only `handwritten.context_line`'s closing sentence.
  - DECISIONS §10 records it and parks the filter, with the known limit.
  - All 1286 tests and ruff pass. A stand-in review is running.

**Files changed:** this entry. In the secrets-split clone: scrub.py, test_plugin_scrub.py, DECISIONS.md. In the stale-sentence clone: handwritten.py, test_plugin_handwritten.py, DECISIONS.md. In the trials folder: unit B's patch.

**Where it stands:** unit B is with slice 3. Both splits are in review, and their patches go to slice 3 once nothing is open.
