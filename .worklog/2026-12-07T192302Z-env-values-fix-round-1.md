**Their words:**

(none since the last entry)

**What I did:**

- The review stand-in reported one bypass, reproduced with probes. A common `.env` password (`admin`, `root`, `postgres`, `OPENSSH`), dropped before the other passes, was part of a key name, a flag or a marker. The passes then kept the secret after it: `admin_password: correcthorse99`, `--admin-password hunter22`, one line of an OPENSSH key. My joined-token call made it worse. It also gave three notes: line parsing was quadratic on spaces in a value; plain settings under names like `TOKEN_ALGORITHM` are dropped from wording; an escaped quote cuts a value short.
- Fix round 1, test first. I added a class test that fills a `.env` with every word of such texts under secret names and checks that each secret still goes, plus an anchor row (`config/smtp_password::tangerines are orange`). Both failed on the code as it stood.
- The fix, *mine*:
  - the other passes now run on the untouched text, and the `.env` values that were whole in it are dropped from their output last;
  - what a pass left of a value it cut short goes too;
  - the name-like list, the joined-token step and the `_SCHEMES` change are gone.
- Also fixed the line parsing, with a speed test, and pinned the escaped quote as a known gap.
- Updated DECISIONS §15. The clone's `./test` passed all seven checks.
- Started a fresh fix-check stand-in on the fixes only. It is still running.

**Files changed:** this entry only, in this checkout. In the scratch clone: `scrub.py`, `test_plugin_scrub.py`, `DECISIONS.md`.

**Where it stands:** waiting for the fix check. This is the unit's one fix round: if the check finds a new leak, I stop and report.
