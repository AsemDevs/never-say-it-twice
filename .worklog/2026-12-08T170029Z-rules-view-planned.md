**Their words:**

read CLAUDE.md, then .worklog/2026-12-08T155359Z-skills-patch-parked.md and the hand over note and patch it points to. new unit: one screen where a person sees what the plugin kept and where. from that patch keep only the rules command, read only, drop remember. words typed after the command must do nothing, and every other prompt stays byte for byte as on 6f7dbd6. plan it, then wait for my yes

(answers to my three questions: "Probe first (Recommended)", "Ignore, show table (Recommended)", "Clone + patch (Recommended)")

yes rules view, with one change. the comments pass lands before you and edits main.py and nominate.py, and the readme pass edits README and DECISIONS. build now, then rebase onto main once both have landed, rerun the test and the fixture check there, and send that patch

**What I did:**

- Read the parked skills hand-over and patch (its sha256 matches the hand-over), the handoff note, and the prompt and Stop paths in the hook.
- A researcher agent answered from the Claude Code docs: the prompt hook gets the typed line; a hook can't rewrite a prompt; words after a skill always reach Claude as an `ARGUMENTS:` line; a plugin skill also runs by its bare name when no other command has it.
- An advisor pass flagged the bare `/rules` question and that a tag in a no-note turn is told back, not silent; I read the Stop code and wrote both into the plan.
- Asked the person three questions (answers above), wrote the plan, and the person approved it with one change: build now, rebase after the comments pass and the README pass land, rerun the tests and the fixture check there, then send the patch.

**Files changed:** this entry only (the plan sits in the session's plan folder, outside the repo).

**Where it stands:** not finished. Next: the probe of bare `/rules`, then the build in a clone in the shared trials folder.
