# Said line: one bug, the person decides; shell check r3 in fix check

**Their words:** none since the last entry.

**What I did:**
- The `reviewer`'s landing review of the said line found one bug, by reading: the secret check reads only the excerpt, not the person's whole words. In "The staging DB password changed. From now on always deploy with hunter2." the excerpt is the second sentence alone, so the value is quoted in the rule file. It left three notes: credential/auth/jwt/bearer/otp aren't counted; words like "keyboard" blank the said line, and that reaches the check-guard judgement; the session note keeps the scrubbed excerpt (documented).
- The said line's two fix rounds were already used in its author's clone, so I didn't send it back for a round. I sent the findings to the job 5 session and am asking the person.
- I swapped the said line out and shell check r3 in (`git apply --index`). `./test` passed all seven checks, and I started the `reviewer` on a fix check of the brace bug and the r1→r3 diff.

**Files changed:** shell-check r3 staged, uncommitted (DECISIONS.md, README.md, guards.py, main.py, shellwatch.py, two test files); this entry.

**Where it stands:** waiting for the shell-check fix check, and for the person's call on the said line.
