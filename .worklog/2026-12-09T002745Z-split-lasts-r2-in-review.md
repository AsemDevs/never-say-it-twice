**Their words:** none. Slice 3's session sent a message: secrets split and lasts about rule were dropped from batch 6. The first because a test value in the scrub tests matches `./check`'s secret grep. The second because a credential in a URL, in a prompt with no secret word, had its password's digest kept in the session note. Its note: a moment kept before secrets split that holds a URL user part quietly stops applying. The person approved both fixes; they land on batch 6's sha once it's pushed.

**What I did:**
- Batch 6 isn't pushed yet (origin is still 643bb3e), and it is staged in this checkout, which I didn't touch. I made a clone in the shared trials folder's split-lasts-r2 folder and committed batch 6's staged diff there as a preview base.
- Secrets split r2: I built the test value in two parts so the grep doesn't match it. I recorded the moment drop as a known limit in DECISIONS §15 (*mine*) and pinned it with a test in the moments tests.
- Lasts about rule r2, stacked on secrets split: the sentences are also skipped when the scrubber would change the prompt (*mine*, in DECISIONS). It has a regression test with two prompts, a URL with user and password and a token alone before the `@`. The test checks that no digest of the secret is anywhere in the note; it fails without the fix. I re-recorded the fixture: the same 2 entries as before. I count the leak as an escape against that unit's first review.
- `./test` in the clone: everything passed but the git-hooks line (fresh clone). `./check`: "no secrets" passed.
- A general-purpose stand-in is doing a fix check on the clone.

**Files changed:** in the clone only: DECISIONS.md, solution/hooks/nsit/main.py, nominate.py, scrub.py, tests (scrub, moments, end ask), the prompt-hook fixture. This entry.

**Where it stands:** not finished: waiting for the fix check, then batch 6's pushed sha to rebuild the patches on.
