**Their words:**

no why as rule, a guessed rule is worse than none. tell job 4 it's yours. instead make the ask for a malformed tag name the exact mistake when the why sits inside the opening tag and there is no rule text, and say where the rule text goes. tests first, then one haiku run each of job2 expiry c, job3 scope d and job5 clean b from your clone to show if the retry now works

**What I did:**

- Told the job 4 session the unit is mine, with the person's words. It confirmed it won't build anything in the tag reader.
- Tests first, in the tag-shapes clone. They failed before the change (8 in the parser tests, 1 in the hooks test):
  - Haiku's tags as written, from job 2 c, job 3 d and job 5 b (first attempts and retries), get the new reason;
  - other mistakes keep their own reason;
  - the reason never quotes the tag's words;
  - a Stop-hook test checks that the ask carries the reason and the log holds no tag words.
  - The old hook test used this same shape for "no closing </nsit>", so it now uses a tag with no `>` for its old point.
- Added `tags.WHY_IN_OPENING_TAG`: it names the mistake and says where the rule text goes, then gives the form. It is used for an unparsed tag whose attributes are followed straight by its why with nothing after (a `_why_without_rule` check in `_malformed`), and for a parsed one with no rule text and a why in the opening tag. Recorded in DECISIONS §4, with the person's "no why as rule".
- The clone's `./test` passed all seven checks after a format and lint fix. Replaying Haiku's final-set tags, 12 now get the new reason.
- Started one Haiku smoke run each of job2-expiry c, job3-scope d and job5-clean b from the clone, in the background. They are still running.

**Files changed:** this entry only, in this checkout. In the scratch clone: `solution/hooks/nsit/tags.py`, `tests/test_plugin_tags.py`, `tests/test_plugin_hooks.py`, `DECISIONS.md`.

**Where it stands:** waiting for the three runs, then a review of the change.
