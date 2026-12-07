**Their words:**

patch updated. it has the json key fix, more secret names and the .env values. the readme text for the secrets section is next to the patch.

**What I did:**
- I read the patch session's suggested Secrets section text next to the patch.
- It lists what the hardened scrubber drops, item by item: about 70 gitleaks shapes, quoted keys, `DB_PASS=…`, the project's `.env` values. That's more exact than the person's "promise nothing exact" rule for that section, so when the patch lands I'll take its facts into the short form and keep the section non-promising.
- The patch can't land yet: Basics is still uncommitted and waiting on my proposed Known limits wording. The person's message didn't answer that.

**Files changed:** none

**Where it stands:** waiting for the person's yes on the Basics wording fix. Then Basics commits and pushes, they run `/checkpoint`, and the patch unit follows.
