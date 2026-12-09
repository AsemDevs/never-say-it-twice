**Their words:** "read 61eee016 commands. keep didnt_run. yes fix round 1"

**What I did:** I read only the Bash command lines of session 61eee016's transcript. The failing call was `npm run test:unit 2>&1 | tail -40; grep -A15 '"scripts"' package.json`, then `npm test 2>&1 | tail -40`. The lessons reader treats any `;` chain with a quote in it as no shape, so it noted nothing, and the Stop ask had nothing to ask about.

The fix is in the scratch clone, folded into the next-turn unit:
- `X; look …` or `X | tail -N; look …`, tried only when every other shape reads nothing, gives X as failed when its output says X didn't run. It is never read as worked. Quoted words in the looks count as plain words.
- Fix round 1, the review's bug: every open failure of an untagged turn is taken along, with what worked cleared, except one that turn's Stop ask already named.
- Fix round 1, the review's note: every prompt now rolls the record over, so an interrupted turn or a `/nsit-rules` turn still counts as the next turn.
- The "didn't run" condition stays, as the person said, and I didn't build the make test / make check test.

Tests added:
- the second live run's exact call, from the prompt to the Stop ask;
- the call shapes the new reader must and mustn't read;
- the review's `npm run` scenario;
- a next turn that runs nothing;
- an interrupted turn;
- a failure the first turn already asked about.

The earlier case 2 test, which used a guessed error text, is replaced. On a fresh copy of main (now a459ba5) with only the new test file added, the new tests fail: 3 failures and 3 errors. In the clone, `./test` passes apart from its git-hooks check. The diff applies cleanly on a459ba5.

I updated DECISIONS call 19 and the how-it-works page. I replied to the audit and cleanup sessions that the fix hasn't landed and I'll send its sha. A fresh general-purpose agent briefed with reviewer.md is now doing the fix check of round 1 and a full review of the new reader shape.

**Files changed:** none in the repo. In the scratch clone: the lessons code, main.py, the new test file, DECISIONS.md, docs/how-it-works.md, on top of the first round.

**Where it stands:** not finished: in review (fix round 1). It goes to slice 3 once the review has nothing open, and then the audit and cleanup sessions get the sha when it lands.
