**Their words:**

> one more read only measurement, my yes for these runs: what the plugin costs per turn. take three ordinary prompts and one correction on a fresh copy of /Users/Shared/nsit-trials/longrun/site, run each once with the plugin and once without, sonnet, headless, same prompts. report input and output tokens and cost per turn for both, the extra context the plugin adds per message, and how often it asked for an extra turn. no fixes, no commits

**What I did:**
- I cloned main (`1a92846`) into a new cost-run folder in the trials folder. I copied the long-run project twice, one copy per arm, and reset both to their last commit with no plugin files. The long-run copy holds rules the plugin kept, and Claude Code loads `.claude/rules/` without the plugin, so the control arm would have loaded them too.
- I wrote one script there that runs the eight sessions: four prompts, each with the plugin and without it.
  - Each session is fresh and headless, on Sonnet.
  - The flags are the eval runner's: the key helper for both arms, and the control arm's environment as the runner sets it.
  - Which arm runs first alternates from prompt to prompt.
  - It records usage per session and per API call, the plugin's injected text, and the Stop blocks.
- All eight sessions were valid: model, folder, key source, plugin present or absent as expected, and success.
- Findings:
  - The plugin adds about 450–460 input tokens per prompt before any rule is kept, and about 885 once a rule exists.
  - It asked for one extra turn in 4: the correction turn. That ask was set off by "For now", read as a time limit.
  - In an ordinary turn ("run the unit tests"), the session-start note about a stale `CLAUDE.md` line led Claude to keep a rule about that line. The rule's said line quotes the unrelated prompt.
  - I reported tokens and cost to the person in the chat. Cost figures stay out of this entry.

**Files changed:**
- this entry;
- in the trials folder's cost-run folder: the plugin clone, the two project copies, the script and the results.

**Where it stands:**
- The measurement is done and reported.
- No fixes and no commits.
- The cost-run folder is left in place.
