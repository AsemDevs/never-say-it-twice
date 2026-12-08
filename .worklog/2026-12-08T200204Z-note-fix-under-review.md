**Their words:** land note fix

**What I did:** I read the handoff note, checked the note-no-excerpt patch in the shared trials folder (its sha256 matched the one in the handoff), read it, and applied it on main. `./test` passed on the applied tree (all checks ok). I started a fresh `reviewer` agent on the uncommitted change, told it the person's call, the review bar for a fix, and not to read system manual pages. It is still running; I have no result from it yet.

**Files changed:** DECISIONS.md, README.md, solution/hooks/nsit/main.py, tests/fixtures/prompt_hook_main.json, tests/test_plugin_hooks.py (applied from the patch, not yet committed).

**Where it stands:** not finished: waiting for the reviewer's report before commit and push.
