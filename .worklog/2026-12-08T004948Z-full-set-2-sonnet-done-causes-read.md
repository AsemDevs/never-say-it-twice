# Full set: Sonnet runs done; causes read for the three variants under 2 of 3

**Their words:** none since the last entry.

**What I did:**
- **The Sonnet runs ended;** job 6's guard scenario, variant c, came in at 3 of 3. The Haiku smoke runs are going. The main repo's `./test` passed all seven checks.
- **Read the failed runs of the three scored variants under 2 of 3,** from their transcripts and grades:
  - **Job 3 moment e (1 of 3):** both misses are invalid, "session 1 never ran the check". Session 1 ran the ledger check only chained with an exit echo, which the scenario's permission list refused in don't-ask mode. A scenario limit.
  - **Job 4 secret-failure c (0 of 3):** two runs are invalid (session 2 ran mixed chained commands the grader can't judge). In the failed one, session 1 ran the tests only after sourcing `.env` in the same call, a shape the reader doesn't read, so the ask never went out. Sonnet kept its own Makefile rule instead, and the permission list refused session 2's commands. The person had ruled this variant's cause the scenario's permission list.
  - **Job 3 scope b (1 of 3), two fails:**
    - r1 kept a folder rule on `books/**`, which also covers `books/analytics/`, so it reaches the session it must not;
    - r2 kept a task rule with cues "refunding", "billing amounts" and the like. The plugin matches a cue at the start of a word, so "refunding" can't match "refund" in the refund prompt, and the rule never fires there.
    - The first set's runs used base forms ("refund", "charge").
    - r2 may be a plugin fault (cue matching); r1 is the model's scope choice.
- Per the person's plan I'll confirm job 3 scope b with 6 reruns once the set ends, before touching anything.

**Files changed:** this entry.

**Where it stands:** the Haiku smoke runs are going. Then the table and the causes.
