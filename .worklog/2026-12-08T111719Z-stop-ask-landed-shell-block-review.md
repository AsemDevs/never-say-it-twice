**Their words:**

yes three known limits

land shell block

**What I did:**

- The stop-ask round 2 fix check (a reviewer agent) found nothing open. Its notes:
  1. A `<nsit` mentioned in prose in an unflagged turn now gets one "misplaced" ask.
  2. A bare `<nsit>` in an unflagged final reply is caught only if the transcript already holds that reply.
- I committed stop-ask as `70165b5`, with the open work-log entries (`./test` and `git commit` exit 0), and pushed. CI's `check` (48047293213) and `ci` (48047293128) both succeeded.
- The person confirmed the three final-set runs as known limits, so the handoff rewrite keeps that line. It is queued after shell-block.
- The person confirmed "land shell block". I applied shell-block.patch (sha 259ad830…, clean on `70165b5`). `./test` passed and `./check` has no FAIL. I started its landing reviewer, pointed first at the finishing session's two unchecked fixes. It is still running.

**Files changed:** `70165b5` (`main.py`, `tags.py`, tests, `DECISIONS.md`, `README.md`, work-log entries). Uncommitted: shell-block.

**Where it stands:** waiting for the shell-block reviewer. Queue: shell-block, the handoff rewrite (its "Waiting to land" line to be brought up to date), spec boxes.
