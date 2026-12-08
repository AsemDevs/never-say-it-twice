**Their words:**

said: last round as proposed. if the check finds anything, send it with those listed as limits

**What I did:**

- **Shell check.**
  - Clone ./test passed after `allow` was dropped. I rebased onto main 0e41a34; ./test passed there too, except the clone's git-hooks check.
  - Sent it to slice 3 as shell-check.patch in the trials folder's reminder-fix folder, sha-256 09e41b8ad75d73c2bda43c39b989d8d68265048787c08277089c2cb8d0ec933d, base 0e41a349841fa87a81f8877c19caff11ed8d9627.
  - Slice 3 replied that the sha matches, all seven checks pass there, and its landing review is running.
- **Said line, last round, as the person approved.**
  - The rule is flipped: pass, pw and pwd count anywhere in a word, except the plain words "pass", "passes", "passed", "passing" and "pwd" with no `=` or `:` after them. Password, passphrase, passwd, token, secret and key count anywhere.
  - Tests cover the fix check's cases, plus a speed test. DECISIONS §6 is updated.
  - Rebased onto 0e41a34. Clone ./test passes except the clone's git-hooks check.
  - Started its last fix check (a general-purpose agent).

**Files changed:** this entry only in this checkout. In the clones: the shell-check patch as sent; in the said clone, scrub.py, DECISIONS.md and tests/test_plugin_scrub.py.

**Where it stands:**
- The shell check is in slice 3's landing review.
- The said line waits for its last fix check. Whatever it finds is listed as a limit, and the unit goes to slice 3.
- Then colon passphrases.
