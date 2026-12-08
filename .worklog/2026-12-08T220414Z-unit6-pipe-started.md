# Unit 6 (a failure hidden by a pipe) started

**Their words:** "one more unit after your current ones, a failing test first: in a long run sonnet ran npm run test:unit 2>&1 | tail -30, it failed, then npm test worked, but no lesson was kept because the pipe made the call exit 0. when a command is piped into tail, head or grep, judge the first command by its output, like Missing script or npm ERR, so the pair is still learned. no lesson from a pipe that really worked. patch and sha to slice 3"

**What I did:**
- I started a fork to build unit 6 in its own fresh clone. It is independent of units 3 and 5, which are still in review. The fork is to:
  - find why the piped failure reads as a success;
  - write the failing tests first: the npm Missing script case through tail, head and grep, a pipe that really worked, and output that only mentions "error";
  - choose a short, precise list of failure markers (*mine*);
  - fix it with a DECISIONS line, run `./test`, and save a patch.

**Files changed:** this entry.

**Where it stands:**
- unit 6: building;
- unit 3: fix check running;
- unit 5: review running;
- units 1, 2 and 4: with slice 3, waiting for the person's word there.
