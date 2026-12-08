**Their words:**

a tag with no add lost a rule: in the final set, job 3 scope d run 2, sonnet wrote an nsit tag with task and no add, the plugin saw no tag, asked with the general ask, and nothing was kept. the log is in the shared trials folder under final-set-2. make that shape not lose the rule, your call how, tests first, unit tests only, then hand it to slice 3

**What I did:**

- **Found the tag.** The run log in the trials folder's `final-set-2` folder has only turn metadata. The reply text was in the run's `turn2.jsonl`, in the eval session's scratch results folder.
  - Sonnet's first reply ended with `<nsit task="export, …">the rule | why: …</nsit>`. The plugin only looks for `<nsit add`, so it saw no tag and sent the general ask.
  - The retry wrote the same tag, plus one line after it, so again nothing was kept.
- **Fix (my call):** a tag whose first attribute is `scope`, `task` or `moment` is read as an add without the word `add`. One shared pattern is used in `_START`, `_TAG` and `_WHY_OPENING` in `tags.py`. Other tags without `add` stay ignored.
- **Tests first:**
  - Parser tests: the run's exact tag is kept; scope-first and moment-first tags are kept; the usual checks, the Haiku shapes and the at-the-end rule still apply; other shapes without `add` stay ignored.
  - A Stop hook test: the rule is kept and nothing is asked.
  - The new tests failed before the change. Unit tests only, no eval runs.
- Added a DECISIONS §4 entry recording this as my call, and a line in the module docstring.
- In a fresh clone of main at `fc41139`, all 693 plugin tests passed and `./test` passed all seven checks.
- Started a review stand-in. It is still running.

**Files changed:** this entry only, in this checkout. In the scratch clone: `solution/hooks/nsit/tags.py`, `tests/test_plugin_tags.py`, `tests/test_plugin_hooks.py`, `DECISIONS.md`.

**Where it stands:** waiting for the review. Then I prove the patch on fresh main and hand it to slice 3.
