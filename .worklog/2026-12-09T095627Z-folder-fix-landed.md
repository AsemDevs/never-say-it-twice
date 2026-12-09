**Their words:** (none since the last entry)

**What I did:** Audit found round 2 of the lesson-folder fix clean, and the light review passed: diff equals patch, `./test`, `./check` with no FAIL, README unchanged. The reviewer noted two new work-log entries from other sessions holding a personal path or email, which `./check` reports as a WARN. I can't edit work-log entries, and the gate needs them tracked, so they went in; I'm flagging them to the person. I committed the fix as 4f14587 (pre-commit `./test` passed), pushed, and watched CI: `ci` and `check` both passed. Audit confirms 4f14587 matches what it reviewed. Audit also read cleanup's stop-ask-r1 patch and found it clean in the code, but its landing waits on cleanup's eval gate, which the person set. I sent the sha to job 4 and cleanup.

**Files changed:** solution/hooks/nsit/lessons.py, main.py, store.py, tests/test_plugin_lesson_folder.py, tests/test_plugin_tail_failures.py, docs/how-it-works.md, DECISIONS.md and .worklog entries (in 4f14587).

**Where it stands:** done for the folder fix. Waiting for cleanup's stop-ask patch, if its eval gate passes.
