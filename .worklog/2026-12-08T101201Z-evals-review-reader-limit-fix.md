**Their words:**

(none since the last entry)

**What I did:**

- The evals reviewer found nothing open. The graders still need behaviour to pass, so a `tasks.md` rule can't stand in for it. `Bash(echo *)` adds nothing the scenarios didn't already allow.
- Its notes:
  1. My reader-limit bullet was false as worded: an existing test reads a working command after a non-look part piped to tail. The example reads as nothing because of a `>/dev/null` redirect.
  2. `target_in_scope` misleads for a task rule.
  3. `find_rule` returns the first copy.
- I corrected the bullet to the redirect cause, keeping the person's quote and the example. `./test` passed. I started a fix check; it is still running.

**Files changed:** uncommitted: the evals patch and the reader-limit bullet.

**Where it stands:** waiting for the fix check. Queue: `.env` leaks, then hand-lines round 2.
