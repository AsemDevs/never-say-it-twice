# Traps

- The file-tools hook (`.claude/hooks/file_tools_guard.py`) refuses `sed`, `awk`, inline python, `cd` and `NAME=value` before a command, and tells you how to rewrite it. Use the file tools, and `git -C` with absolute paths for another folder.
- The `<work-log>` block in `CLAUDE.md` and earlier `.worklog/` entries are guarded: an edit is refused (`.claude/hooks/worklog_guard.py`), and pre-commit refuses a changed block.
- Pre-commit refuses a tree the `reviewer` agent hasn't passed. Never run the reviewer's verdict command yourself, and don't edit while a review runs (DECISIONS, "Repo setup", "Reviewed-tree check").
- A fresh clone fails `./test`'s git-hooks check until `./setup` is run; the other checks still say whether the code passes.
- While the tree has uncommitted changes outside `.worklog/` that differ from the last tree `./test` passed, the stop hook (`.claude/hooks/untested_stop.py`) asks you to run it or say why not, even after a turn that changed nothing.
- Eval children run under `/Users/Shared/nsit-trials`, never in this repo; ask the person before any run (`evals/CLAUDE.md`).
