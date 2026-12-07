**Their words:**

> yes reviewer line. yes keep less, before the job 3 runs.

**What I did:**

- I added the approved reviewer line to the reviewer agent's file, merged into its "look for" line: for a bug an earlier review flagged, check the same outcome through every path.
- I added "whenever", "every time", "each time" and "have to" to the word list (the person's call from earlier).
- I measured them on the blind sets, the fresh set and the held-out set: nothing changed, no new hits and no new false hits, because the phrases appear in neither.
- On the eval scenarios, every correction is now nominated, job 3's five included. One more plain task is nominated: job 6 c's session 2 ("…raise it whenever the API answers…").
- I re-pinned both in the scenario test and recorded the result in DECISIONS ("Widened again") and the spec.
- `./test` passed (exit 0). I started one reviewer on this unit. It is still running; I have no result yet.
- "Keep less" (the prompt note saves only which commands it names) comes next, before the job 3 runs.

**Files changed:** `.claude/agents/reviewer.md`, `solution/hooks/nsit/nominate.py`, `tests/test_plugin_nominate_scenarios.py`, `DECISIONS.md`, `notes/spec.md`

**Where it stands:** waiting for the reviewer on the word-list unit.
