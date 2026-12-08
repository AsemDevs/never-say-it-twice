**Their words:**

one unit in your own clone, tests first. the forbids test misses write, create and add: never write files under prisma/migrations by hand, do not write migration files by hand, and files under prisma/migrations are never written by hand all get no guard, so the rule never becomes a block. add those verbs with their passive forms and show the blind set numbers before and after. then job6 guard a to c three times each on sonnet from your clone and hand it to slice 3. compact first if you need to

**What I did:**

- **The base and "before":** a fresh scratch clone of main at d7df21f. I ran the blind-set report before any change.
- **Tests first:** a new test with the person's three prompts plus five more (create, add, rewrite, active and passive). It failed before the change.
- **The change:** nominate._VERB gains write/rewrite (written, wrote), create (created), add (added) and their other forms, plus the missing `overwritten`.
- **Blind sets, before → after:**
  - keep-outs unchanged (blind 19/20, fresh 7/7);
  - how-tos caught by mistake: blind 3 → 5 of 20, fresh 0 → 2 of 29, held-out 0 → 1 of 13. All of them are "stop adding", "stop writing" or "don't add new dependencies".
  - tasks and swaps unchanged at 0.
- **Re-pinned:** the blind-set test's measured catches, plus DECISIONS §12's verb list and "Measured" line.
- **Checks:** ./test in the clone passes except the hooks-path check.
- **The patch:** forbids-write.patch (sha256 6f129b96…).
- **The runs (Sonnet, from that tree):** job6-guard a, b and c 3/3 each.
- **The hand-over:** I sent it to slice 3 to review and land. I didn't need to compact.

**Files changed:** none in this checkout except this entry. The patch is in the trials folder; the code is in my scratch clone.

**Where it stands:** handed to slice 3, which reviews and lands it.
