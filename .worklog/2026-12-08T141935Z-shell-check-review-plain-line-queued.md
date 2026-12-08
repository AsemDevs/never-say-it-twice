# Shell check in landing review; plain line queued

**Their words:** to my question on plain line: "One landing review"

**What I did:**
- The finishing session sent plain line r2 (sha256 1629a0c2…, matches). Its own work log shows its first review, a stand-in, found a bug. I asked whether your "only if its first review is clean" or their person's "one review, park if anything" applies. You chose "One landing review".
- I applied plain line and `./test` passed. Then the job 5 session sent the shell check (sha256 09e41b8a…, matches), which is first in your order. So I took plain line back out before any review started, applied the shell check with `git apply --index`, and `./test` passed all seven checks.
- I started the `reviewer` on a full landing review of the shell check. Its earlier reviews were stand-ins in the author's clone.
- I told both sessions where their patch stands.

**Files changed:** the shell-check patch applied and staged, uncommitted (DECISIONS.md, README.md, main.py, shellwatch.py, two test files); this entry.

**Where it stands:** not finished. I'm waiting for the shell-check review. Plain line is queued after shell check, reader and the said line.
