**Their words:** none since the last entry. (Their approval of the plan, with six changes, is quoted there.)

**What I did:**

- **Unit A, `7eeebce`, `feat(dev)`: the file-tools guard.** I wrote `.claude/hooks/file_tools_guard.py`, a PreToolUse hook on Bash.
  - It denies `sed`/`awk`, `python3 -c`, python fed on stdin, `perl -e`/`-p`/`-i` and shell variables, and points to Read, Grep, Edit and Write.
  - It matches command position only, and it fails open (the person's call).
  - It fired live in this session with no restart: `sed -n 1p README.md` was denied. Later it also denied my own `echo $?`.
  - `evals/run --dry-run` worked. Eval children don't load it.
  - Reviewer agent: 3 rounds, 2 fix rounds. It found shell keywords, perl `-l`/`-0`, `command -v`, `bash -lc`, shell heredocs, long shell options and a doubled message.
- **Commit 1, `7f79493`, `build`:**
  - `ruff.toml`: `required-version` 0.17.6, py38, line length 120, `evals/run` in, `evals/projects` out.
  - I found that this ruff version also formats Markdown, so Markdown is excluded from formatting, with `force-exclude` on.
  - CI uses astral's pinned standalone installer, checked on all 3 jobs. `./test` checks only the pin at this stage.
  - Reviewer: 2 rounds, 1 fix round (3 nits).
- **Commit 2, `134c870`, `style: ruff format`:** pure formatter output, with all 22 files' AST identical to before. Reviewer: 1 round, 3 layout nits, fixed in commit 3 so this one stayed pure.
- **Commit 3, `3317bb2`, `style`: style and type fixes, no behaviour change.**
  - The ruff findings are cleared, and pyright's 19 errors are down to 0.
  - Per-line `noqa`s, each with its reason: BLE001 ×6, TRY004 ×1.
  - The held-out prompts' AST is identical to both HEAD and the pre-format commit, so the strings are byte-identical.
  - `ruff format --check` and `ruff check` are now on in `./test`.
  - `.git-blame-ignore-revs` lists the format commit. I dropped my extra `./setup` line after the reviewer raised a missing-file risk on older checkouts.
  - Reviewer: 2 rounds, 1 fix round.
- Each push was approved by the person. CI passed on all 3 jobs for every sha.

**Files changed:**
- `.claude/hooks/file_tools_guard.py`
- `.claude/settings.json`
- `ruff.toml`
- `.git-blame-ignore-revs`
- `test`
- `.github/workflows/ci.yml`
- `DECISIONS.md`
- every tracked Python file outside `evals/projects/`, plus `evals/run`

**Where it stands:** done; all four commits are pushed and green. Escapes: 0. Pyright isn't a gate, and it never sees `evals/run`, which has no `.py` suffix. This entry stays uncommitted until the next unit.
