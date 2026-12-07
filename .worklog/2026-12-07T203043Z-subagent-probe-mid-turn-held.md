# Subagent probe ran; the mid-turn build is on hold

**Their words:**
> yes subagent probe. hold the mid-turn build after it. i will do my own run of the plugin first, it will show if tags get lost in real use

**What I did:**
- **Told the other session** that I'll rebase the branch-merged patch once it sends job 5's sha. This followed its message that the patch is queued behind job 5.
- **Ran the subagent probe:** one `claude -p` run on Haiku in a throwaway trial, with project hooks that only log what they get (`MessageDisplay`, `SubagentStop` and `Stop`). The prompt had Claude write a tagged line, ask a general-purpose helper to write a tagged line, then write a final tagged line. The leak scan and secrets gate were clean.
- **What it showed:**
  - `MessageDisplay` fired twice, for the main conversation's two messages only. The helper's message never fired it.
  - The helper's text reached only `SubagentStop`, marked with `agent_id` and `agent_type`, under the same session and prompt id.
  - `Stop` got only the final message.
- **Held the mid-turn build,** as the person asked.

**Files changed:** this entry in the repo. In scratch: the probe template's settings (added the `SubagentStop` logger).

**Where it stands:** the probe is done. The mid-turn unit is on hold until the person's own run. The branch-merged rebase waits for job 5's sha from the other session.
