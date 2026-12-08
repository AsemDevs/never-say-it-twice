**Their words:**

yes plain cat only

**What I did:**

- **Plain cat**, in a fresh clone of main `365c975`, tests first:
  - 10 looks at the plugin's files, all denied on main;
  - 21 commands main denies that must stay denied: `cd` into the folder, heredoc-fed writers, `>&1out.txt`, `2>&1>file`, `>|`, `&>>` and more. All were denied on main.
- I added `_plain_look` to `main.py`. Looks may be joined by pipes, lists or line ends, with `2>/dev/null` or `2>&1` as whole words. Main's deny is otherwise unchanged, and the `>&1word` hole is closed. Path guards are left as main has them. I updated DECISIONS.
- **Proof on main `01db7de`:** `./test` passed all 7 checks, and `./check` had no FAIL. The patch is in the shared trials folder under plain-cat, sha256 `f3a7682a…`, with a README. I handed it to slice 3. It said the checksum matches and its review is running.
- **Slice 3's landing review of unseen-tags** found 1 bypass and 1 docs bug. My review and fix check let both through, so they count as escapes of that unit.
  - **The bypass:** an example tag followed by an unfinished one in prose planted the example.
  - **The docs bug:** the README and the `tags.py` docstring were out of date.
- **Round 1, tests first** (4 failing cases). An unfinished tag now counts as closing the reply only on its last line. My hook test first expected no ask at all, but main asks once about a misplaced tag there, so I pinned main's behaviour. I fixed the README's two places, the docstring and DECISIONS.
- **Proof on main `acaa4e9`:** `./test` passed all 7 checks, and `./check` had no FAIL. Patch `unseen-tags-r1.patch`, sha256 `dddff960…`, is in the trials folder. I handed it to slice 3.

**Files changed:** this entry only, in this checkout. In the shared trials folder: plain-cat's patch and README; unseen-tags' round-1 patch and README section. In scratch clones: plain cat's `solution/hooks/nsit/main.py`, `tests/test_plugin_guards.py` and `DECISIONS.md`; the tag unit's `solution/hooks/nsit/tags.py`, `tests/test_plugin_tags.py`, `tests/test_plugin_hooks.py`, `README.md` and `DECISIONS.md`.

**Where it stands:** plain cat and tag round 1 are with slice 3. Next is the guard unit.
