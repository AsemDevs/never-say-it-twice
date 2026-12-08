**Their words:**

(none since the last entry)

**What I did:**

- The forbids verb-list reviewer reported nothing open. Its two notes:
  1. On a "stop adding…" restatement, forbids is now true, so a plain `Edit(glob)` guard with no check is no longer refused for a rule said twice.
  2. A forbidding turn is never a lesson, so "don't forget to add a test" keeps a failed-then-worked command as the person's rule.
- As the person said to hold it, I reversed the patch out of the tree with `git apply -R`. The patch file stays in the trials folder.
- Reworded my DECISIONS night bullet to say the verb list is held and the replace-form unit lands on the scrubber's terms. Added a held item with the review notes to the spec's Finishing list. `./test` passed and `./check` has no FAIL. I started a reviewer on this docs-only unit; it is still running.

**Files changed:** uncommitted: `DECISIONS.md`, `notes/spec.md`.

**Where it stands:** waiting for the docs reviewer, the scrubber fix, the replace-form unit and the full set's table.
