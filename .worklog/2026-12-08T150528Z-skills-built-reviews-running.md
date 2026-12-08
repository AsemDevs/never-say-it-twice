**Their words:**

yes skills plan with one cut: nothing under evals in the patch, no new project, no scenarios, no grade.py change. run the proof from your trials folder. yes skills runs

**What I did:**

- In my clone, before any plugin change, I wrote `tests/prompt_hook_outputs.py` and recorded main's prompt-hook output for every scenario and blind-set prompt plus eight near misses, in an empty project and one with kept rules. That is 452 hashes, the same on two runs (fixture sha256 4ddf85c9…).
- Built the hook change: `nominate.typed_skill` and `nominate.stated`, and `main._typed` plus a small change to `on_prompt`. Only a line starting with `/never-say-it-twice:rules` or `/never-say-it-twice:remember` is read as the words after the command.
- Revised the two SKILL.md files. `rules` now lists the folder with `ls`, since this build has no Glob tool.
- Wrote `tests/test_plugin_skills.py`, and updated the manifest and marketplace descriptions, a README section, and a DECISIONS entry with the person's calls and mine. Nothing under `evals/`.
- `./test` in the clone: all checks passed.
- Started plugin-dev's `skill-reviewer` on the two SKILL.md files, and a general-purpose agent as a stand-in for the repo reviewer on the code and tests. Both are still running. The Sonnet runs wait for them, in case the skill text changes.

**Files changed:** in this repo, none (this entry only). In my clone: `solution/hooks/nsit/main.py`, `solution/hooks/nsit/nominate.py`, `solution/skills/rules/SKILL.md`, `solution/skills/remember/SKILL.md`, `solution/.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, `README.md`, `DECISIONS.md`, `tests/test_plugin_skills.py`, `tests/prompt_hook_outputs.py`, `tests/fixtures/prompt_hook_main.json`.

**Where it stands:** not finished. Waiting on the two reviews, then the approved Sonnet runs, then the patch after the finishing session's job 1 unit.
