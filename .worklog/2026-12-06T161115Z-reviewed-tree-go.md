**Their words:**

yes build it after the gate review, own commit before job 6. two things: a stale marker from a crashed reviewer cant block edits forever, clear it at session start or let it expire. and checkpoint commits, only the handoff and worklog, must still go through

**What I did:**

- I passed on the researcher's answer: SubagentStart and SubagentStop exist, carry `agent_type`, and can be matched on it. SubagentStop fires when a subagent finishes; PostToolUse on the Agent tool fires at launch for a background agent.
- I set out how the reviewed-tree check will cover the person's two points (below). I changed no files except this entry, because the gate reviewer is still running.

**Files changed:** none (this entry only).

**Where it stands:** waiting for the gate review. Next: fix its findings and commit the gate. Then build the reviewed-tree check as its own commit, have it reviewed, and push only after that.
