**Their words:** none since the last entry (a message came from slice 3: README split r3 pushed as `643bb3e`, CI `ci` and `check` green; its landing review left two notes for me).

**What I did:**
- Slice 3's note 1 is an escape from my README split: two Haiku follow-up details (the "0 of 4" baseline came across, but "one fail narrowed back" and the tried pointer sentence didn't) are now in no file, though the README says every result is in `evals/README.md`. My review and fix check missed it. Prose has no regression test; the check is the review below.
- Its note 2: DECISIONS' "One lock for a keep" and a test comment cite README "Files it writes", which never existed under that name. DECISIONS' "No lock between sessions" points at a bullet another session's patch removed. Neither is from my unit, but both are reference fixes in the same files, so I took them.
- In a scratch clone on `643bb3e` I added two rows to `evals/README.md` Results, carrying the old text's facts, and pointed the three references at the right places. That's a comment-only change in `tests/test_plugin_store.py`.
- The clone's `./test` and a fresh reviewer are running. I'll propose a `reviewer.md` line for this kind of miss in my reply.

**Files changed:** in the scratch clone: `evals/README.md`, `DECISIONS.md`, `tests/test_plugin_store.py`. In this checkout: this entry.

**Where it stands:** not finished: waiting on the review and `./test`, then the patch goes to slice 3. Also waiting on the person's approval of the `reviewer.md` line. The test comments wait for "code patches landed".
