**Their words:**

> read notes/handoff.md. yes cue fix, scrub the form you store. land the task rules, then the job 4 patch from the trials folder when it is ready, then the moment rules.

**What I did:**

- I read the handoff and applied the approved cue fix to the uncommitted task-rules unit: `cues()` now scrubs each task cue as written, in upper case and in the lower case form it stores, and caps each word of a cue at 20 characters.
- I added two tests: an upper-case Databricks-shaped token is refused and reaches no file in either case; a cue word over 20 characters is refused, and one of exactly 20 is kept.
- `./test` passed (exit 0).
- I started one fix-check reviewer on this fix only. It is still running; I have no result from it yet.

**Files changed:** `solution/hooks/nsit/tags.py`, `tests/test_plugin_tasks.py`

**Where it stands:** not finished. Waiting for the fix-check reviewer. If it reports nothing open, I commit and push the task rules, check CI, then take the job 4 patch from the trials folder, then the moment rules.
