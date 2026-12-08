**Their words:**

(none since the last entry; this follows the stand-in review's report)

**What I did:**

- The stand-in review of the client-password and URL unit found 2 bugs (leaks) and 3 notes.
  - Bug 1: a `\` or `^` continuation ending in CRLF counted as a command break.
  - Bug 2: a `;`, `|` or `&` inside a quoted argument (a mongosh URL's `&`) cut the command.
  - Notes: quadratic time on `-p-…` runs; lost text for Docker port mappings, `-p,` and URLs with `?`, `#` or `,` before `@`; one test passed with the break logic removed.
- Fix round 1, test first (14 failures):
  - a line ends only at an uncontinued break, CRLF included, so `;`, `|` and `&` no longer end it;
  - a `-` value is skipped before it is read;
  - ports and port mappings stay, and a value needs a letter or digit;
  - a URL user part with no `:` stops at `?`, `#` or `,`.
- Two test inputs were adjusted where other passes rightly drop `MYSQL_ROOT_PASSWORD=x` and `authSource=…`. I updated DECISIONS §15 with the new rule, the costs and the round.
- All 1281 tests and ruff pass. A fresh fix check is running.

**Files changed:** this entry. In the trials clone: scrub.py, test_plugin_scrub.py, DECISIONS.md.

**Where it stands:** not finished. I'm waiting for the fix check. This is round 1; a second failed round on the same problem means I stop and report.
