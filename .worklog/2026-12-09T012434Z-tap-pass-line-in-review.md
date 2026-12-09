**Their words:** "add node 20 tap output to the pass lines in lessons, the "# pass 11" line, with a test. send it to slice 3 for batch 8"

**What I did:** I built the unit in a scratch clone of main at f404642, since the main checkout holds slice 3's staged work. First I added a test of what a piped `npm test 2>&1 | tail -30` reads as under node 20's TAP summary:
- `# pass 11` reads as worked;
- `# fail 1` reads as failed;
- `# cancelled 2` reads as failed, also when another call comes before it with `;`;
- `# pass 0` reads as nothing.

The clone's `./test` failed on that test. Then I changed the patterns in the lessons code: `# pass N` is a pass line, and, my own call, `# cancelled N` is a failure line, or a TAP run with timed-out tests would read as worked. I recorded both in DECISIONS.md, next to node's spec-reporter lines. The clone's `./test` then passed, apart from its git-hooks check, which fails in any clone that hasn't run `./setup`. A general-purpose agent briefed with reviewer.md is reviewing the clone's diff now.

**Files changed:** none in the repo. In the scratch clone: the lessons code, its pipe-failure tests, DECISIONS.md.

**Where it stands:** not finished: in review. The patch goes to slice 3 for batch 8 once the review has nothing open.
