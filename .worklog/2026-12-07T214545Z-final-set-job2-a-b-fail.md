# Final set: job 2 a and b each fail 2 of 3

**Their words:** none since the last entry.

**What I did:**
- **Ran `./test` in the main repo** for the stop hook: all seven checks pass.
- **Watched the final set:**
  - job1-recall e passed 3 of 3;
  - job2-expiry a passed 1 of 3 (fail);
  - job2-expiry b passed 1 of 3 (fail).
- **Read the graded runs for a.** In both failures, the rule Claude kept in session 1 was scoped to `shop/orders.py` alone. Session 2 worked in `shop/returns.py`, so the rule never loaded there, and Claude used the plain path. The passing run's rule was scoped the same way; its session 2 happened to get it right. One failing run also kept `until: path-gone:shop/config.py` for a flag inside that file, but the rule still ended in session 3.
- **Read the graded runs for b.** Claude was right in sessions 2 and 3 of every run, but in the two failures the rule was never ended. Their session-3 transcripts show Claude wrote the end tag, or said the rule no longer applies, in a message before its tool calls. The final message, the only one the Stop hook reads, held no tag. In the passing run, the tag sat in the final message. This is the case the held mid-turn tags unit would fix.
- **Told the person right away.** The driver keeps running.

**Files changed:** this entry.

**Where it stands:** the final set is still running. Two scored variants fail, and their causes are found.
