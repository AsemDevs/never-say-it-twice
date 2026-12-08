**Their words:** none since the last entry (the stop hook asked for `./test` or a reason; I said it isn't run in this checkout because the person said never to run it here).

**What I did:**
- The reviewer of the README split found 1 bug and 3 notes. The bug: my edited test comment was 122 characters, over the 120 width; ruff's default rules don't flag it. I cut it to 116.
- I took note 1: the results sentence now says "every scored variant but the three below".
- I took note 2: my merged job 2 row read as if an end you say is retired at session start; it now says only an end the plugin can check is.
- I left note 3: older spec and DECISIONS lines pointing at the README for earlier results. They were already there, and none points into the moved section.
- A fresh fix check and `./test` are running in the clone.

**Files changed:** in the combined scratch clone: `README.md`, `tests/test_plugin_guards.py`. In this checkout: this entry.

**Where it stands:** not finished: waiting on the fix check and `./test`.
