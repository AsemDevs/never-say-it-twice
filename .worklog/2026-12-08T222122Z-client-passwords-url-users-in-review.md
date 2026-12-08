**Their words:**

next unit, goes first, a failing test for each: two secrets still get kept. mysql -u root -p S3cur3Prod99! orders_db keeps the password after -p, and https://abc123456789xyz@github.com/org/repo.git keeps the token before the @. scrub a value after -p or --password on mysql, psql and similar commands, and the user part of any url with an @ even without a colon. check DB_PASSWORD = letmein too. patch and sha to slice 3

**What I did:**

- Slice 3 had landed batch 2 (refused end, symlinks) as 1a92846. I cloned that main into a cli-url-secrets folder in the shared trials folder.
- Wrote failing tests first for each of the three, in a new ClientPasswordsAndUrlUsers class: 16 failures. Kept-text cases sit beside them: `-p orders_db` (mysql's prompt form, where the word is the database), psql's port, `ssh -p`, `git add -p`, an `@` after the host, and lower-case code with a spaced `=`. I removed the old pin that kept `mysql -u root -phunter2 shop`, since the person's call overrides it.
- Code in scrub.py:
  - `_drop_client_passwords` reads `-p` only in the same command as a listed database client. Joined, the value goes. Spaced, it goes when it holds a digit or a symbol. Ports and references stay.
  - The URL pattern drops any user part before `@`.
  - A spaced `=` after an all-capitals name reads as tight.
- Recorded it in DECISIONS §15 with the accepted costs (`ssh://git@` loses `git`, a letters-only spaced password stays, a short code word after a capitals name goes) and limits (`redis-cli -a`, the scp form).
- All 1279 unit tests (including the 466 ordinary lines and the recorded prompt-hook outputs) and ruff pass.
- Started a stand-in reviewer on the clone. It hasn't reported yet.

**Files changed:** this entry. In the trials clone: solution/hooks/nsit/scrub.py, tests/test_plugin_scrub.py, DECISIONS.md.

**Where it stands:** not finished. I'm waiting for the stand-in review; the patch and its sha go to slice 3 once nothing is open.
