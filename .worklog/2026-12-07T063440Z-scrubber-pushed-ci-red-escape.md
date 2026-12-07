**Their words:**

(none since the last entry)

**What I did:**

- The anchor fix check (a fresh reviewer) reported nothing open, with four nits:
  - §15 (c) still says "the anchor is still scrubbed whole", but the code now splits it before scrubbing;
  - the secret-named-path test doesn't check that the literal's first word survives;
  - an anchor with no `::` skips the bare pass, as before;
  - the handoff says "Not a `/checkpoint`".
  Its verdict stamped the tree.
- I committed `39aae4e` (the hooks ran `./test`: all passed) and pushed it to main, as the goal approved.
- I reran job 1 variant c (plugin arm, `claude-sonnet-5-5`, run `20261207T063040Z-job1-correction-c-plugin`): **pass**, all valid. The secrets gate is clean; the token shows as `[redacted]` in the kept rule.
- **CI failed on `39aae4e`**: the scrubber speed test took 2.9 s against a 1 s limit on the CI runners. This is an escape: the reviewers didn't catch it, CI did. By reading, the cause is one of the speed inputs I added (32-hex runs joined by `-`), which hits the older `_URL_CREDENTIALS` regex: its scheme part scanned from every word start to the end of the run, which is quadratic. That was a known open issue in the handoff.
- Fix: the scheme is capped at 32 characters. Regression tests: those inputs in a speed test of their own (0.5 s), and credentials in a URL with a 19- and a 32-character scheme are still dropped. `./test` passed. I didn't time the old regex locally to confirm the cause; this machine was under 1 s before.
- The stash isn't dropped (CI isn't green). Job 6 isn't started: the 08:00 stop is about 25 minutes away.

**Files changed:** `solution/hooks/nsit/scrub.py`, `tests/test_plugin_scrub.py`; `39aae4e` committed and pushed.

**Where it stands:** a fresh reviewer is checking the CI fix; then commit and push, and check CI by full sha. Then the handoff, with why I stopped (the 08:00 stop).
