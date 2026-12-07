## Their words

(no new message since my last entry; the fix check's report arrived)

## What I did

- The fix-check `reviewer` (round 1) confirmed the named-pipe fix, but found that my other two fixes each opened a new leak:
  - running the `.env` pass last let an earlier pass cut a value short, so the rest of it was kept;
  - leaving out the settings-group parts stopped `REDIS_AUTH`, `BASIC_AUTH`, `SECURE_AUTH_KEY` and the like counting as secret.
- It also listed 5 nits, recorded here, not fixed:
  - `[[redacted]]` from a `redacted` placeholder;
  - the `.env` name test duplicating `_secret_name`;
  - `scrub_anchor`'s bare pass running after the env pass;
  - the spec's 26 h total not reflecting job 4 moving to the other session;
  - an all-digit password not dropped for its name.
- Round 2, which I wrote, tests first (5 failures seen):
  - `.env` values are dropped first, while whole, except a value that reads as a key name or a marker, which is dropped last;
  - a settings-group part counts as secret when it is the name's last part or right before `key`.
- `./test` passes. DECISIONS §15 is updated to match.
- Started a fresh `reviewer` for round 2's fixes. This is the second fix round on the `.env` pass: if it fails, I stop and report.

## Files changed

solution/hooks/nsit/scrub.py, tests/test_plugin_scrub.py, DECISIONS.md

## Where it stands

Not finished: waiting for the round 2 fix check.
