**Their words:**

(none since the last entry)

**What I did:**

- My reviewer on the reminder fix's code half found 2 bugs, by reading:
  1. In an unflagged turn, a tag at the end but refused when parsed ("no why") was told it was "not at the end of the reply", because the transcript walk found that same final message.
  2. `str.splitlines()` cut a prompt holding U+2028 into pieces, so the walk crossed into the previous turn and asked about its tag.
- Its notes:
  1. A tag quoted from a file in Claude's own text still triggers the ask.
  2. A misplaced tag next to a valid closing tag is still dropped silently.
  3. A missing note can spend the ask on a retry that can't be kept.
- I wrote a failing test for each, then fixed `_no_tag` (a parse reject is told its own reason; the transcript walk runs only when there are none) and `_earlier_tag` (split bytes on newlines before decoding). `./test` passed and `./check` has no FAIL.
- I started a fix check; it is still running.

**Files changed:** uncommitted: the patch (`main.py`, `nominate.py`, `tags.py`, `tests/test_plugin_tag_place.py`) plus my two fixes and two tests.

**Where it stands:** waiting for the fix check, and for the person's three answers from my last reply (after-block, "code half only", scope c and d).
