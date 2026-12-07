**Their words:**

(none since the last entry)

**What I did:**

- The CI-fix reviewer's real report: the diagnosis holds (the input `("ab12" * 8 + "-") * 3000` and `_URL_CREDENTIALS`), and every pass is now linear on the speed inputs. The cap lets no real scheme through. One bug, older than the diff: the scheme class left out `_`, so `oracle+cx_oracle://app:<password>@db1/orcl` kept its password. Nits, recorded and not fixed:
  - the JWT branch of `_SHAPES` has the same unbounded shape (`"eyJ-" * 25000`);
  - the long-scheme test sits in `Speed` and doesn't check that scheme and host survive;
  - the "2.9 s" comment was the whole old test's time;
  - the 32-character cap is recorded only in a code comment, not in DECISIONS.
- I added `_` to the scheme class, and `oracle+cx_oracle` and `redshift+redshift_connector` to the long-scheme test. `./test` passed. A fresh reviewer is checking only this fix (the one fix check).

**Files changed:** `solution/hooks/nsit/scrub.py`, `tests/test_plugin_scrub.py`.

**Where it stands:** waiting for the fix check. Then commit, push (approved), check CI by full sha, drop the stash if green, and the handoff with why I stopped (the 08:00 stop, 07:00 UTC).
