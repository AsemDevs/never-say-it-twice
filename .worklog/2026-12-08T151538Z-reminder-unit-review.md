# Reminder unit in landing review

**Their words:** none since the last entry.

**What I did:**
- The finishing session sent the reminder unit (remind-all r1, sha256 db8b05f1…, matches) and guard case rebased onto 3cfe8ce (sha256 14f3a137…, matches). Its README quotes its person's call: the reminder goes out on every message, and the word list only decides when to insist at Stop. It reports a real-screen run on Sonnet that kept the person's three examples and nothing from six plain turns.
- On the person's call, the reminder unit goes to the front. I applied it (`git apply --index`), `./test` passed all seven checks, and I started the `reviewer` on its landing review.

**Files changed:** the reminder patch staged, uncommitted (DECISIONS.md, README.md, main.py, nominate.py, two test files); this entry.

**Where it stands:** waiting for the reminder unit's review. Then guard case, the job 3 scope b fix if it arrives, and the python check last.
