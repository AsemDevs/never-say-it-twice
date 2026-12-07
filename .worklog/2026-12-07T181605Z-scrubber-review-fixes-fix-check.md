**Their words:**

(none since the last entry)

**What I did:**

- The review stand-in reported one bug, one bypass and three notes. It said it reproduced each with probe scripts:
  - bug: Turkish `ı` or `İ` (and `ſ`, or the Kelvin sign) after "basic" made `scrub()` raise, so the hook stepped aside and kept nothing for that prompt;
  - bypass: a short value under `SECRET_KEY`, `JWT_SECRET_KEY`, `AUTH_KEY` or `--secret-key` was kept;
  - note: a curl command continued over lines with `\` kept its `-u` login;
  - note: over-redaction (`password: 8 characters minimum`, `token: 1h`, any word after a scheme), and quoted `$VAR` references dropped;
  - note: speed fine, and no regression in the earlier passes.
- Wrote the tests first in the clone and saw them fail: 9 failures and 4 errors.
- Fixed in `scrub.py`:
  - the Basic pattern is ASCII-only;
  - `secret` and `auth` were added before `key`;
  - a line continued from a curl line with `\` is read too;
  - a login or quoted flag value made only of references stays.
- The multi-line curl note leaks a secret, so I fixed it rather than listing it. I fixed the references too, since it was cheap. The other over-redactions are pinned as accepted costs.
- Updated DECISIONS §15 in the clone. `./test` in the clone passed all seven checks, after one ruff format fix.
- Started one fix-check stand-in on those four fixes only. It is still running; I have no result yet.

**Files changed:** this entry only, in this checkout. In the scratch clone: `solution/hooks/nsit/scrub.py`, `tests/test_plugin_scrub.py`, `DECISIONS.md`.

**Where it stands:** waiting for the fix check. Then the patch, its README, the fresh-clone proof, and the hand-over to the slice 3 session, which also carries the person's new call on runs.
