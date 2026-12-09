**Their words:**
- "second case for your fix: headless sonnet on the shipped build, prompt: Run the unit tests for me: npm run test:unit. If that one doesn't work, run whatever this project uses instead. claude ran npm run test:unit, it failed, then npm test passed in the same turn, no tag. the log says no tag in a nominated turn and none tried; not asked. the unpaired ask should have fired. find the cause in the ask's condition and fix it for any failed then worked pair, not for this prompt. failing test first from this case, plus a second test with a different pair such as make test failing and make check working. fold it into the same unit"
- (the person declined my read of that session's transcript, then added both plugin data folders as working folders) "continue"

**What I did:**
- **The review of the next-turn fix**, by a general-purpose agent briefed with reviewer.md, reported:
  - one bug: a failure is taken along only when nothing at all worked after it in turn 1, so an `npm run` that lists the scripts defeats the fix;
  - two notes: a failure can be taken along past the next turn when that turn has no Stop (an interrupted turn, or `/nsit-rules`); and any different command that works in the next turn pairs, whatever the person answered.
- **Probe of the ask's conditions:** I ran a probe script from the scratchpad against the clone's plugin, read-only. With this prompt, nothing is forbidden, `npm test` isn't named, and npm's Missing-script error counts as didn't-run. So on the inputs as described, every condition of the ask passes.
- **The case 2 test**, added to the clone: a failed `npm run test:unit` with npm's error, then `npm test` passing, and no tag. It passes on the clone as it stands: the ask fires.
- **The advisor** (a helper model) told me not to name a cause before the test or the run's own record showed one.
- **The run's own record**, in the person's plugin data folder:
  - four sessions share that prompt;
  - three have a lessons record (`npm run test:unit` failed and didn't run, `npm test` worked), and the log shows three rules kept at the same second;
  - the fourth, the one whose Stop logged "none tried; not asked", has no lessons record at all, and its log has no line saying a call was skipped.
  - So no failure was ever noted in that session: the ask had nothing to ask about. The cause is upstream of the ask, in how the failing call was read. Most likely it was a call whose exit code was 0, or one in a shape the reader skips without a log line, such as `npm run test:unit || npm test`.
- I tried to read that session's Bash commands from its transcript. The person declined that read, so I don't know the exact call. I made no code change for case 2, didn't build the make test / make check test, and haven't fixed the review's findings yet.

**Files changed:** none in the repo. In the scratch clone: the case 2 test added. A probe script in the scratchpad.

**Where it stands:** blocked: waiting for the person. The cause is not in the ask's condition, and the exact call isn't known.
