**Their words:**

reminder unit: slice 3's fix check found the second bug still open through a path the fix missed. one more round on that path only, test first. if the fix is not small, take the duplicate change out and send the unit without it, because the 22 of 30 measure was run without it

**What I did:**

- The slice 3 session had reported the open bug: `repeat` checked only the scope, and task and moment rules read as scope `*`. So a rule repeated with the same words but another task or moment was only logged; for example, widening a push-only rule to always-on was lost.
- Round 3, on that path only, tests first; both failed before the fix.
  - In store.add, a repeat of a kept rule also needs that rule's task and moment in state.json to match the new tag's. It's 8 lines, small, so the duplicate change stays in, per the person's condition.
  - DECISIONS §5's duplicates bullet is updated.
- I rebased onto main `2dda8ef` (the job 3 fix landed) with no conflict. `./test` passes six of seven checks, and `./check` has no FAIL. I sent remind-all-r3-on-2dda8ef.patch (sha256 `5e3c6ff2…`) to the landing session. The fix check's three notes are untouched, as the round was on that path only.

**Files changed:** this entry. In scratch clones: store.py, test_plugin_hooks.py, DECISIONS.md (reminder unit). In the shared trials folder: remind-all-r3-on-2dda8ef.patch.

**Where it stands:** with the landing session before the 17:00 UTC freeze.
