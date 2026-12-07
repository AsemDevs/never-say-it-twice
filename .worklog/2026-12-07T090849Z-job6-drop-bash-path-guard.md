# Job 6: Bash coverage for path guards dropped, fix check started

**Their words:**
- "yes drop bash for path guards"

**What I did:**
- While I waited, the goal's Stop hook blocked my stops about ten times. Each time I restated that I was waiting on the person. I drafted a product bug report about that loop, kept locally. The person sent it with `/feedback`.
- On the person's call, removed fix 3 from `guards.py`: `bash_targets`, its helpers, their imports and docs, and the Bash branch for path guards.
- Replaced its tests with one that pins the accepted miss: a path guard never matches a Bash call. Also removed the hook-level Bash test.
- Rewrote DECISIONS.md's bullet as "A path guard doesn't look at Bash", the person's call, with why: the first review's bypass, then two failed fix rounds.
- `./test`: all passed.
- Started a fresh `reviewer` for the fix check of the removal. It hasn't reported.

**Files changed:** `solution/hooks/nsit/guards.py`, `tests/test_plugin_guards.py`, `DECISIONS.md`.

**Where it stands:** waiting for the fix check. If it reports nothing open, I make two local commits, units 1 and 2, and stop. Never pushed.
