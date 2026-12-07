**Their words:**

(none since the last entry)

**What I did:**

- The review stand-in found one bug, reproduced: Haiku's unclosed `rule="…"` shape was refused as "not at the end of the reply" when the reply ended in whitespace. The match took the trailing whitespace, so it ran past the end boundary.
- Its notes:
  - `| why:` then a long whitespace run with no `>` was quadratic (10 s at 100,000 spaces);
  - a repeated `rule=` attribute kept the last one;
  - an unclosed `rule=` tag with another tag after it isn't kept.
- It confirmed that a quoted tag still can't plant a rule, that every old refusal holds, and that both shapes reach the same scrub.
- Fix round 1, tests first. The new tests failed before the fix.
  - The unclosed branch became a lookahead after the `>`.
  - The colon why now runs straight to the `>`, which ends the quadratic case.
  - A repeated `rule` attribute is refused.
  - The third note is recorded in DECISIONS §4 as still refused.
- The clone's `./test` passed all seven checks. The replay of Haiku's final-set tags is unchanged.
- Started a fix-check stand-in. It is still running.

**Files changed:** this entry only, in this checkout. In the scratch clone: `solution/hooks/nsit/tags.py`, `tests/test_plugin_tags.py`, `DECISIONS.md`.

**Where it stands:** waiting for the fix check. The hand-over waits for the job 5 session's fix on main.
