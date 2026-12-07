**Their words:** none since the last entry.

**What I did:**
- The fix check on Basics reported:
  - fixed: the push deny forms, the spec's push wording, the committed work-log entries and the MIT licence;
  - open: two bugs and four nits.
- The two open bugs:
  - The README's Secrets section still promises more than the scrubber does. A value under a quoted JSON key (`"password": "…"`) isn't caught, because the key pattern needs `=` or `:` right after the name. The secret names are a closed list of seven, so `DB_PASS=` and similar names with a short value are kept. Neither gap is written down anywhere.
  - `evals/README.md` still describes the push ask rule that Basics removed.
- The README's secrets wording has now failed two rounds, so I stopped, as CLAUDE.md says. I wrote out the fix I'd make for the person to approve. One part of it is a real scrubber gap: a JSON-quoted password is kept.
- I made no edits after the report.

**Files changed:** none

**Where it stands:** blocked: waiting for the person's call on a second fix round for Basics, and on where the JSON-key gap gets fixed.
