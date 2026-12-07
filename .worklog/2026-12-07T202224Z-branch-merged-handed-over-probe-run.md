# Branch-merged unit handed over; the MessageDisplay probe ran

**Their words:** none since the last entry (the probe was approved earlier: "after that, yes MessageDisplay probe").

**What I did:**
- **Recorded the fix check's two notes as known limits** in DECISIONS §9:
  - tags aren't left out of the proof search;
  - `origin/feat` with a local `feat` asks.
- **Ran job 2 e on the fixed code** (`claude-sonnet-5-5`, building evidence):
  - control: fail;
  - plugin: pass. The rule was retired "because: branch `new-orders` is merged into main".
  - Leak scans and secrets gates were clean.
- **Rebased onto main as it now stands** (the scope move and the other session's speed-bounds commit have landed):
  - fresh clone, the patch applied clean;
  - `./setup`, then `./test`: all seven checks pass.
- **Wrote the patch and README** into a branch-merged folder in the shared trials folder, and sent the other session the path and sha256 to land with its named reviewer.
- **Ran the `MessageDisplay` probe** on Haiku in a trial, with project hooks that only log what they receive. In `claude -p`:
  - the hook fires once per assistant message, with the full text, including the text before a tool call and its tag;
  - it carries the same `prompt_id` as the Stop hook;
  - Stop gets only the final message.
- **Measured one plugin hook call** at about 70 ms.
- **Asked the advisor.** It said to store no message text, keep stdout empty, make Stop idempotent, and look up the output, subagent and batching rules first.
- **The researcher agent looked them up:**
  - empty stdout most likely leaves the text as it was, which the docs imply but don't state;
  - the hook holds each batch until it returns;
  - there is no matcher;
  - in an interactive session the final batch can be empty;
  - the docs don't say whether subagent messages fire it.
- **Applied the end-text patch on top of the branch-merged unit** in the newest clone: all seven checks pass. The mid-turn reading itself is not built.

**Unit report (branch-merged):**
- `./test`: exit 0 in the clone and in the rebased proof clone.
- `git commit`: none. The other session lands it.
- Reviewer findings:
  - review: 1 bypass, 1 bug, 3 notes, all fixed;
  - fix check: nothing open, 2 notes recorded as limits.
- Fix rounds: 1.
- Escapes: none.

**Files changed:** this entry in the repo. In the shared trials folder: the branch-merged patch and README. In scratch: the probe template and the newest clone.

**Where it stands:** branch-merged is handed over. The mid-turn unit is waiting on the person's approval of a second probe for subagent messages.
