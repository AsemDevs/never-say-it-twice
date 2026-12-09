**Their words:** "here is what actually failed in a live run on the shipped build. turn 1, my prompt: Run the unit tests for me: npm run test:unit. claude ran npm run test:unit 2>&1 | tail -60, got Missing script: "test:unit", read package.json scripts, found test, and ended with: do you want me to run npm test instead? no tag. the stop hook kept nothing and did not ask, since no different command had worked yet. next session npm run test:unit was not blocked and failed again. job 4 in the brief says: when something fails, remember how the project really works so the next session doesn't fail the same way. it doesn't say same turn. fix it: when a turn ends with a command that didn't run or failed and no tag, and the next turn in the same session runs a different command that works, keep the pair or ask once like the unpaired ask. a plain yes from me in between still counts. failing test first that replays exactly this, turn 1 ends with the ask, turn 2 is my yes and npm test passing. build in a clone, review, update the same turn wording in the readme and docs, then send to slice 3. nothing else changes"

**What I did:** I built it in a scratch clone of main at 64f9ecb. The main checkout holds slice 3's staged work, so I left it alone.

The test came first. A new test file replays the live run:
- turn 1: the prompt, then `npm run test:unit 2>&1 | tail -60` with npm's Missing script lines, ending with Claude's question and no tag;
- turn 2: "yes", then `npm test 2>&1 | tail -60` passing;
- then the reminder, the Stop ask, the lesson kept from the answer with its guard, and the deny in the next session.

It also checks five more cases:
- a tag after the reminder is kept with no ask;
- nothing is taken along when turn 1 tried a tag;
- nothing reaches a third turn;
- nothing crosses into another session;
- the failed command working in turn 2 settles the failure.

The clone's `./test` failed on the replay before the change.

The change:
- each Stop marks the turn's lessons record when the turn ended with no tag;
- the next prompt's record takes along that turn's failures nothing worked after, once only;
- from there the reminder, the lesson, the guard and the Stop ask work as before, and the reminder and the ask say the failure was in the last turn.

I updated the same-turn wording in two README rows, four places in the how-it-works page, and added DECISIONS call 19. The clone's `./test` then passed, apart from its git-hooks check. The README is at 128 lines. A general-purpose agent briefed with reviewer.md is reviewing the clone now.

**Files changed:** none in the repo. In the scratch clone: the lessons code, main.py, nominate.py, a new test file, README.md, docs/how-it-works.md, DECISIONS.md.

**Where it stands:** not finished: in review. The patch goes to slice 3 once the review has nothing open.
