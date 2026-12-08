# Plain line parked; guard case needs a rebase

**Their words:** none since the last entry.

**What I did:**
- The `reviewer`'s landing review of plain line found two bugs by reading. First, the scrubber runs over the whole `<rule>: <reason>` line, so for a rule ending in a word like "token", the reason is replaced with "[redacted]" (e.g. `not kept: Never log the session token: [redacted] of r1`). Second, a guard with `check=` is shown as "blocks edits in src/**" when it only blocks edits that add the checked text. It also left three notes: the missing-file note covers session start only and relies on Claude; "nothing when nothing changed" now rests on one test; the hand merges are clean.
- On the person's call ("one review, if it comes back with anything, park it"), plain line is parked. I took it out of the tree and sent the findings to the finishing session.
- Guard case no longer applies on 3cfe8ce (main.py fails at line 854). I asked the finishing session for a rebase.

**Files changed:** this entry. The tree is main 3cfe8ce with nothing staged.

**Where it stands:** plain line parked. I'm waiting for guard case rebased onto 3cfe8ce, or the reminder unit if it comes first. The python check (v3) stays last.
