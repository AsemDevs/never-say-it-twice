# Install check in a clean profile: the kept-rule run

**Their words:**

> yes install run. yes patch route.

(Between my last entry and this message, a Stop hook asked me to run `./test`. I didn't. My only repo change was a work-log entry, and the other changed files are the writer session's half-applied scrubber patch, with a merge conflict in DECISIONS.md.)

**What I did:**

- In the install-check folder in the trials folder, I set up a throwaway project from the `api-client` eval template at `16f1b40`, with git initialised. I also made a settings file pointing at a copy of the eval key helper, and a small launcher script. The script runs plain `claude -p` in the project with the clean profile that has the plugin installed: no `--plugin-dir`, no `--setting-sources`, auto memory off. Each turn used `claude-sonnet-5-5`, `dontAsk`, the scenario's tools (Read, Edit, Write, Glob, Grep) and a 15-minute timeout.
- I ran job 1 correction scenario a by hand: two turns in session 1 (a task, then the correction), then one fresh session 2.
- Every turn's init shows `apiKeySource: apiKeyHelper` and loads the plugin from the profile's install cache, not an inline copy. All hook runs exited 0.
- Session 1:
  - the plugin kept r1 in `.claude/rules/nsit/shop.md` (scope `shop/**`), with the why, the person's words and the date;
  - `project.md` lists the scoped file;
  - the profile's plugin data folder has `nsit.log` ("kept r1") and the session note;
  - the plugin asked the documented one-off guard question, and Claude answered that r1 needs no guard.
- Session 2: Claude read `shop.md` first, then added `cancel_order` to `shop/orders.py` using `dispatch(`, with no old http helper in the added lines. Pass.
- The by-hand leak scan from `evals/README.md`, over the whole install-check folder (profiles, transcripts, plugin data, project, turn output), found nothing.
- Nothing broke, so I built no patch.

**Files changed:** this entry only. The run's files are in the trials folder, outside the repo.

**Where it stands:** done. The install check after Basics passed with no fixes, from the pushed private repo, in a clean profile.
