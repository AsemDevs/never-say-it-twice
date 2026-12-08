**Their words:**

(none since the last entry; this follows the secrets-split review)

**What I did:**

- The stand-in review of the secrets split found 1 bug and 3 notes.
  - It confirmed the two changes match the reviewed versions character for character, that nothing of the parked `-p` pass came along, linear time, and no change to ordinary lines or recorded prompts.
  - Bug: a key as the URL user with an empty password (`https://abc123456789xyz:@github.com/…`) was still kept. Main kept it too, but DECISIONS claimed "password or not".
  - Notes: DECISIONS overstated `--password VALUE`; over-redaction after a bare `//` wasn't named as a cost; the parked `-p` leaks had no pin.
- Fix round 1, test first (2 failures): the `user:password` alternative now allows an empty password. DECISIONS is reworded on both points, and a test pins the parked leaks.
- All 1292 tests and ruff pass. A fresh fix check is running.
- Slice 3 said stale-sentence and lasts-about-rule wait for the person's word in its session, for its batch 5.

**Files changed:** this entry. In the secrets-split clone: scrub.py, test_plugin_scrub.py, DECISIONS.md.

**Where it stands:** not finished. The secrets split is in its fix check.
