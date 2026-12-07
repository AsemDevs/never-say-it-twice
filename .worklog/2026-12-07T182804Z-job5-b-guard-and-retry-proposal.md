**Their words:**

yes b needs the guard, then yes rerun b. also when the wider never match fires the note must not tell claude to add no new rule if it is a different rule, add a test for that

**What I did:**

All of this was in my scratch clone, tests first each time.

- **The wording:** the restatement note and the Stop ask that follows it are now conditional. The note says "this may say rule rN again … If it is a different rule, keep that rule as usual". The ask says "if this turn says rule rN again … If this turn was about a different rule, say so in one line". A new hook test checks both with "Never print a secret into the logs, mask it first.": the new rule is kept, and neither text says "add no new rule" or "nothing new is kept".
- **b's grade:** the `clean` grader takes `needs_check_guard`, now set on variant b. It passes only when a live logging rule has an Edit/Write guard whose `check` matches the wrong call (`print(`). I added a test with one passing and five failing shapes. `kept_guard` now reads through a shared `kept_entry` helper.
- **The rerun:** I reran b's plugin arm once (Sonnet), as approved. The guard was there (`check="print("` on `Edit(shop/**)`) and no rule was added. But the run failed: the CLAUDE.md line was never removed.
  - The cause: in turn 2, the first tag had no `why:`, and the rule was kept on the retry Stop. A Stop that is already a retry sent no asks, so the proposal was raised but never shown, and turn 3's "yes" had nothing to apply.
  - The fix: on a retry, the proposal asks raised in that same stop still go out (at most one more block, since a proposal is raised once). A new test covers it.
- The clone's `./test` passes. I didn't run b again: the approval was for one rerun.

**Files changed:** none in this checkout except this entry (the changes are in the scratch clone).

**Where it stands:** waiting for the person: another rerun of b is needed to show the fix works in a real run.
