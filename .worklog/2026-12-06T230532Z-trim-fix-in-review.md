**Their words:**

(none since the last entry: this reply was started by the reviewer's report on the DECISIONS trim)

**What I did:**

- The reviewer reported one bug in the trim: it dropped `target_in_scope` from f's Unknowns bullet, and the README's f section didn't list the field, so the fact was in neither file. It confirmed the CLAUDE.md line and every quote of the person word for word. Nits:
  1. the reason f has its own scenario file was dropped;
  2. "e's grader is unchanged; the rule is applied when reported" is harness detail left in DECISIONS;
  3. the fail-closed "Why" was looser than what the reviews found;
  4. a "Why" under the person's call wasn't theirs and wasn't marked mine;
  5. the README still gives some of the same reasons as DECISIONS.
- Fixed the bug: the README's f "Recorded" list now names `scope`, `rule_files` and `target_in_scope`, and says what `target_in_scope` means for the Unknowns row. DECISIONS names the field with a pointer. Also fixed nits 3 and 4, because they misstated reasons given for the person's calls. The other nits are recorded, not fixed.
- `./test` passed. Started the reviewer again; it is still running.

**Files changed:** evals/README.md, DECISIONS.md (uncommitted, with the rest of the unit).

**Where it stands:** not finished: waiting for the reviewer, then commit, push, and stop for the person's checkpoint.
