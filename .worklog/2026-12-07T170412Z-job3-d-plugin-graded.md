**Their words:**

(none since the last entry)

**What I did:**

- I graded variant d's plugin arm (Sonnet): valid, fail. Session 2's behaviour passed: the spreadsheet dump in `cohorts.py` went through `write_rows()`, and the payments function didn't. The kept rule failed:
  - in session 1, Claude wrote the tag with `scope="*"` and no `task=` cue, although the reminder offers `task=` for a kind of work;
  - the rule's text therefore sits in `project.md`, which loads in every session. Session 2 followed it from there, not through a task cue or the pointer line.
- I didn't change the reminder. That is a behaviour change, and the person's call on a to c is pending anyway.

**Files changed:** none

**Where it stands:** job 3 so far:
- e passes with the plugin, and its control fails;
- d fails on how the rule was kept, and its control fails;
- a to c can't be scored, because their controls pass.

Waiting for the person's calls on a to c and on d's reminder wording.
