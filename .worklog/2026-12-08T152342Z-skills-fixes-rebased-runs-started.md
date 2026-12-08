**Their words:**

none since the last entry (the two reviews reported).

**What I did:**

- plugin-dev's `skill-reviewer` found 3 problems in `remember` that could lose a rule or keep a wrong one, 4 in `rules` that could put wrong text in the table, and smaller gaps. Examples: state.json's entries sit under its `rules` object; a guard's `check` was not shown; the tag form was in backticks; no scope example. I fixed all of them in the two SKILL.md files.
- The general-purpose stand-in reviewer reported nothing open, with three notes:
  - main had moved to 3cfe8ce, so the fixture was stale;
  - words typed after `rules` were dropped;
  - a guard's `check` was not shown.

  I fixed the second and third.
- Moved the clone onto 3cfe8ce. I resolved one conflict in `on_prompt`: the new `mentions_secret` field is judged on the same words as the excerpt. I re-recorded the fixture on 3cfe8ce with the hook change taken out (sha256 bbc8ff84…), then put the change back. The `rules` skill now also names the not-quoted source form.
- `./test` in the clone: all checks passed.
- Started a fresh general-purpose stand-in for the fix check, on the fixes only. Started the four approved Sonnet runs from the clone: rules, and remember a, b and c. Both are running.
- The finishing session's job 1 unit is not on main yet, so the patch waits for it.

**Files changed:** in this repo, none (this entry only). In my clone: the same files as the last entry, revised.

**Where it stands:** not finished. Waiting on the fix check and the runs, then the rebase on the job 1 unit and the patch.
