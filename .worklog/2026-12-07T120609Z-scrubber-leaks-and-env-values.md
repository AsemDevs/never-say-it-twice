**Their words:**

one more for the patch before slice 3 lands it. the basics review found two leaks, they are in slice 3's last work-log entry: a json quoted key keeps its value, and names outside the seven known ones keep theirs. fix both, tests first, and update the patch in the trials folder.

also drop any value that sits in the project's own .env files wherever it shows up in what we keep, exact match, and say so in the readme and decisions.

for the .env values: not plain settings like production, localhost or a port number. only values under secret looking names or values that look random, so a rule's wording is not eaten.

**What I did:**
- I read the slice 3 session's last work-log entry for the two leaks.
- In my scratch clone, I wrote tests first and saw 16 failures. Then:
  - a quoted key (`"password": "…"`) now loses its value, and a quoted value goes whole;
  - names are now split into parts, and parts such as `pass`, `pwd`, `auth`, `session` and `jwt` count;
  - `key` counts only after a word like `api` or `encryption`, because an existing pinned test keeps `key: OAuth2ClientCredentialsFlow`;
  - dashed names are read together (`X-Api-Key`).
- For the `.env` values, I wrote tests first (6 failing). Then the scrubber reads the `.env*` files in the project's top folder at each hook call and drops a value wherever it shows up, as an exact, whole match. Only values under a secret-looking name, or that look random, count, as they narrowed it. `main.py` passes the project folder in.
- I pinned the accepted costs and gaps in tests, and recorded both changes and their words in DECISIONS §15 and the build section.
- I didn't touch the README, because the live one is the other session's uncommitted rewrite. I wrote its Secrets text into a file next to the patch.
- `./test` passed in the clone. The patch applied to a fresh clone at `9cf685d`, where `./test` also passed. A three-way apply against a copy of the live DECISIONS gave the same single §15 (c)/(d) conflict as before. `./check` flags the same four files as before.
- I rebuilt the patch and rewrote its README in the trials folder. No reviewer has seen it, and I ran no eval for these changes.

**Files changed:** this work-log entry only, in this repo. Outside it: the patch, its README and the new Secrets-section text, in the trials folder's `scrubber-hardening` folder.

**Where it stands:** done: the patch is ready for the slice 3 session. Waiting for them on an eval rerun, since behaviour changed after the last run.
