**Their words:**

> from the hackathon page, "How it's scored": We score every entry automatically, the same way. Your plugin plays unseen versions of the scenarios, three tries each, then a longer project from start to end. A model then reads what your plugin kept and checks that it says why, where it came from, and where it applies.
>
> now here is what i was thinking: rules live in .claude/rules, grouped by area, one file per area, so they only load where they matter. each rule remembers who said it and why, knows when it stops applying, and keeps a bit of proof from the code so we notice when it's gone stale. it learns from corrections, but also when a command fails and claude finds the one that works. if a rule keeps getting broken we block instead of nagging. and it never stores a secret.
>
> what i'm not sure about. a rule in .claude/rules either loads every session or waits until claude works on matching files, so nothing fires when a command runs. where do rules about commands live and how do they fire?
> - who decides what is worth keeping, a pattern match in a hook, or claude with a script checking what it writes.
> - i've read that .claude/ is protected so writes there might prompt or get refused. is that true, who writes the rule files and what if it's blocked?
> - the project the plugin might work in, may already have a claude.md or rules people wrote by hand before or in middle of a project, how does the plugin work with those: dedupe against them? propose changes to them? never overwrite them?
> - the plugin checks every write for secrets. should it also block reads of .env files and keys, or leave that to the projects deny rules? as i think of optimizing the turns the plugin would do.
> - after weeks of work, how do we keep the rules few and clear, so claude does not get lost in them or fill its context unnecessarily, and a reader can still follow them, and if that cause extra costs on the plugin from turns or tokens how do we keep that small?
> where is yours better than mine and where is mine better? then grill me on what is still open, a round at a time with what you would pick, look things up yourself instead of asking me. don't write anything yet

**What I did:**

- I started a docs helper agent (claude-code-guide) to look up the Claude Code facts behind their questions. It reported back from the official docs: path-scoped rules load when Claude reads, writes or edits a matching file; `paths` is the only frontmatter key Claude Code reads; Claude's own Edit/Write to `.claude/` prompts in default/acceptEdits mode and is denied in dontAsk mode; PreToolUse hooks can filter by command with `if`; `SessionEnd` hooks get 1.5 seconds; async hooks are killed under `claude -p`; `--bare` skips hooks but also skips the subscription login.
- While the agent was running I sent a short holding reply and wrote no log entry for it. This entry covers it.
- I asked the advisor model to review my plan for the reply. It said to test the two facts the docs left open rather than guess them.
- I built a throwaway test plugin in a scratch folder outside the repo and ran one `claude -p` session with it. It showed that a hook script can write `.claude/rules/` even in dontAsk mode, and that a PreToolUse deny reason reaches Claude word for word. Nothing in the repo was touched.
- I answered their six questions, compared their design with mine, and gave grilling round 1 with my picks.

**Files changed:** none in the repo (only this work log entry was added; the test plugin lives in the session scratch folder)

**Where it stands:** Waiting for them to answer round 1 of the grilling.
