**Their words:**

yes replace form, tests first, unit tests only, no eval runs, then hand it to slice 3

**What I did:**

- I cloned main fresh at `d7df21f` into a scratch folder. I made it from this checkout and reset it to origin's main; nothing was written here.
- Tests first: a new test checks that a replace tag with the why inside its opening tag and no rule text is shown the replace form. It failed before the change.
- The change: added a `WHY_IN_OPENING_TAG_REPLACE` message that shows `<nsit replace="rN" scope="…">…</nsit>`. Both places that refuse this mistake now pick it for a replace tag.
- Added one line to DECISIONS next to the existing record of this refusal.
- The clone's `./test` passed all seven checks after a one-line format fix. No eval runs.
- Started a review stand-in. It is still running.

**Files changed:** this entry only, in this checkout. In the scratch clone: `solution/hooks/nsit/tags.py`, `tests/test_plugin_tags.py`, `DECISIONS.md`.

**Where it stands:** waiting for the review. After it, I hand the patch to slice 3.
