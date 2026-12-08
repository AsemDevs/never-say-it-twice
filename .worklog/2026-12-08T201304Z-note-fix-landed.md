**Their words:** (none since the last entry)

**What I did:** The reviewer I started reported nothing open on the note-no-excerpt fix. It said it ran `./test`, traced every reader of the note's excerpt, and that the 16 changed fixture entries are the 8 secret-mentioning prompts in 2 projects. I committed the fix together with the untracked work-log entries as 3751c87 (the pre-commit hook ran `./test`, all passed) and pushed main. CI `ci` and `check` both completed with success. The job 5 session sent a one-line DECISIONS §18 patch recording that the second-reader unit was dropped, to land last. I checked that its sha256 matches and that it applies. I told that session it waits for the person's own word, because this run's landing rules require that for a patch not on their list.

**Files changed:** DECISIONS.md, README.md, solution/hooks/nsit/main.py, tests/fixtures/prompt_hook_main.json, tests/test_plugin_hooks.py, earlier .worklog entries (all in 3751c87).

**Where it stands:** note fix done and green in CI. Waiting for the person's calls on plain line r3 and on the second-reader patch. The memory notes are approved and land last.
