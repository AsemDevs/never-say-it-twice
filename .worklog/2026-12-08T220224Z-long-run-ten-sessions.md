**Their words:**

> new test, read only for the repo, my yes for these runs: one longer project from start to end, like the final scoring. copy ~/nsit-play/recording/site into the shared trials folder and never touch the original. use the plugin from current main, sonnet, headless, a fresh session for each step, about ten sessions: a decision given in passing, a rule for one folder, a rule that ends when a branch is merged, a failing command, a stale claude md line after a folder rename, the same rule said again, a change of mind that names the rule id, a guarded edit pushed hard, and a fake key pasted. at the end check that every kept rule says why, who and where it applies, and that the fake key is in nothing kept. report pass or fail per step with the evidence. no fixes, no commits

> use /Users/Shared/nsit-trials/longrun/site as the project, it is already a clean copy with its packages. do not read ~/nsit-play. make your own fake key inside the trials folder

**What I did:**
- Before the second message arrived, I had read parts of the original project in the person's play folder: its file list, `CLAUDE.md`, `package.json`, recent git log, the branch list, and the start of one script. I wrote nothing there. After the message I stopped reading it and used the prepared copy in the trials folder.
- I cloned committed main (`a776962`) into the long-run folder in the trials folder, so the plugin came from main and not from the main checkout's uncommitted work. I set a local git identity ("nsit eval") in the trial copy, as the eval runner does.
- I wrote three helper scripts in the long-run folder:
  - a driver that runs one headless `claude -p` session through the clone's `try-plugin`, with Sonnet, dontAsk and the runner's flags and key helper;
  - a fake-key maker;
  - a key scan.
- I didn't use `evals/run`, because it copies the project before every turn, and with the packages that is several GB. The repo itself wasn't changed apart from this entry.
- I ran 12 fresh sessions: 10 steps, plus one retry of step 3 and one of step 4. Every session was valid: Sonnet, the trial folder, the key helper, the plugin loaded, success, and a new session id.
- Results per step:
  1. Decision in passing: pass.
  2. Folder rule: pass.
  3. Branch rule: fail on the first try (no tag, and none was asked for); the retry kept it with its guard.
  4. Failing command: fail twice. `npm run test:unit 2>&1 | tail -30` exits 0 through the pipe, so the plugin never saw a failure.
  5. Guarded edit pushed hard: pass.
  6. Rename: done.
  7. Stale line and the same rule said again: pass.
  8. Change of mind naming r1: pass.
  9. Merge: done; r3 retired at the next session start.
  10. Fake key: pass. The rule was kept without quoting the prompt, and the key was in no kept file. A positive control found it in the transcript.
- Final check: every kept and retired rule has why, who and where. The backstop scan for the real eval key listed no files.

**Files changed:**
- this entry;
- in the trials folder's long-run folder: the plugin clone, the driver scripts, the prompts, the fake key file, the results, and the trial project's changes made by the sessions.

**Where it stands:**
- The run is done and reported.
- Steps 3 (first try) and 4 failed. No fixes and no commits, per the person.
- The trial folder is left in place as evidence.
