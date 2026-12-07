# Install check done: the marketplace install's hooks fire in the throwaway profile

**Their words:**
> logged in. keep the 56551c0 install, no redo. no README fix, the repo will be public at hand in and the slash form is the kit's own wording

**What I did:**
- **Ran `smoke.sh` once** on the logged-in throwaway profile: one `claude -p --model haiku` run in a fresh throwaway git project (no `.env`, no `CLAUDE.md`), with no `--plugin-dir` and no `--setting-sources`. Claude answered "Hello!".
- **The debug log shows:**
  - the plugin's `hooks.json` read from the install;
  - SessionStart, UserPromptSubmit and Stop each ran the plugin's `run.sh`, named as `never-say-it-twice@never-say-it-twice`, with status 0 in 77–88 ms.
- **The plugin left** a session note in the profile's own plugin data folder.
- **The earlier run that failed on login also fired SessionStart and UserPromptSubmit,** both status 0, before it stopped.
- **Found one thing to note:** for a folder marketplace, Claude Code runs the plugin from the clone's `solution/` folder itself, not the cached copy, so the install depends on the clone staying put. The GitHub-form install lists no such source folder.
- **Made no README change,** as the person said.

**Files changed:** this entry. In the shared trials folder, the smoke project and debug log in the install-check run folder.

**Where it stands:** done. No code changed, so there was nothing to review or commit.
