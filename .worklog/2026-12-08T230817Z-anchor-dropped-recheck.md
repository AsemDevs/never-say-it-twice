**Their words:** (none since the last entry)

**What I did:** The reviewer on the rebuilt batch 4 found one bug, in anchor ignored folders. Its `git ls-files --ignored --exclude-standard` can lazily fetch a skip-worktree .gitignore blob in a sparse partial clone, against §18. It found the other five patches clean. Its notes: the anchor tests use the developer's real git config; the run.sh killer doesn't reap its signalled sleep on TERM and waits the full limit if SIGTERM was ignored at start; handwritten still checks only top-level folders. I removed the anchor patch with a reverse-apply of its own file (no hand merge was involved); `./test` passed. A fresh `reviewer` is checking just the removal, still running. I sent the bug and notes back to the finishing session.

**Files changed:** staged, not yet committed: DECISIONS.md, README.md, solution/hooks/nsit/lessons.py, main.py, ownfiles.py, solution/hooks/run.sh, tests/fixtures/prompt_hook_main.json, and tests.

**Where it stands:** not finished: waiting for the recheck of batch 4. The edit-guard pre-check, stale rename and anchor ignored folders are back with their builders.
