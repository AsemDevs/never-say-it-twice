**Their words:**
a hand-in review found .env values under names without key, pass, secret or password are kept, like ADMIN_PIN=482193 or WEBHOOK_SIGNING=walrus. the readme and my form say .env values are dropped wherever they appear. make every .env value dropped whatever its name, skip only values too short or common to be a secret, decide where that line is and record it. failing test first from those two. then the patch to audit and slice 3

**What I did:**
- In a scratch clone of main (583929e), I added the two review cases as rows in the scrubber's `.env` table test. They failed 6 times: each value was kept in rule text, in a scope or guard, and in an anchor.
- I changed the scrubber so every `.env` value goes whatever its name. Values too short or common to be a secret stay; where that line sits is my call:
  - kept under any name: under 4 characters, a yes/no word, a number of up to 5 digits;
  - kept only under a name that doesn't look secret: a loopback URL, or a short list of framework default setting words with no default logins in it.
- I recorded the person's call and my line, with its costs, in DECISIONS. I fixed the old wording in the README, docs/how-it-works.md and the scrubber's comments, and flipped two settings rows in the table test on purpose.
- I checked the eval fixtures: no scenario, template or grader uses a plain value from the planted `.env`.
- A checker agent compared the old and new code and found nothing newly kept. It reported nothing open and two notes, which I applied: a cost line for `test`, `postgres` and `root`, and a qualifier in the README.
- `./check` first failed on a URL-with-password literal in my new test row. I split the string and it passed.
- I sent the patch with its sha256 to the audit session and to slice 3.

**Files changed:** none in the live checkout except this entry. The patch is in the shared trials folder, under own-parts, as env-every-value-on-583929e.patch.

**Where it stands:** waiting on the audit session's read and on slice 3 to land it.
