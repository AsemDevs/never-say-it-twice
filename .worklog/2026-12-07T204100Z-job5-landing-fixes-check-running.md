**Their words:**

slice 3 is sending you four findings from the landing review. smallest fix for each, tests first, one fix check, then hand over again. if any of them needs a second round, stop and tell me

(Slice 3's session sent the findings itself: a replace that disarms a guarded rule, a "replaces:" pointer that outlives its line, a scrubbed path written into CLAUDE.md, and a quadratic word scan; plus notes on SessionStart walking the project twice, Bash changing a pending line, and two context lines for one stale line.)

**What I did:**

- **The base:** in a fresh scratch clone of main `56551c0` (the `.env` unit and the speed bounds), the job 5 patch applied cleanly. `./test` and `./check` passed; `./check`'s one WARN is about older work-log entries on main.
- **Tests first:** I wrote one or more tests per finding, and all of them failed before the fixes. The speed test failed at 7.3 s.
- **The fixes, smallest each:**
  1. A `replace` of a guarded rule is refused unless this turn's prompt names its id, as for an `end` tag. Claude is told the old rule stays.
  2. The "replaces:" pointer comes off a rule whenever its proposal settles.
  3. A moved path or command the scrubber would change raises no edit proposal.
  4. A negation looks at most 8 tokens ahead: the slow shapes went from 0.65 s and 5.7 s to about 0.03 s together. The bound is 0.2 s, as main's speed tests are set.
- **One older test changed:** it replaced a guarded rule without the prompt naming it, so it now sets that, and also checks the refusal.
- **Docs:** four lines in DECISIONS §16.
- **Checks:** `./test` passes.
- **The fix check:** I started the one fix check, a read-only agent, on the four fixes.
- **Not touched:** slice 3's notes (a) to (c). The person asked for the four findings only.

**Files changed:** none in this checkout except this entry (the fixes are in the scratch clone).

**Where it stands:** waiting for the fix check; if any finding needs a second round, I stop and tell the person.
