# Mid-turn tags unit started; the end text on every prompt is built

**Their words:** "do not wait for job 2 to land. start the mid-turn tags unit now on top of the scope move in your clone, and keep the two as separate patches"

**What I did:**
- **Recorded the scope move's tree** in my scratch clone as this unit's diff base, so the two stay separate patches.
- **Built the end text on every prompt, test-first** (7 new tests, red first):
  - once a rule is kept, a prompt with no correction word gets the text on how to end a rule on its own;
  - a `state.json` with no rule in it no longer counts, which covers the other session's review note that the stale-line list alone created it;
  - an unreadable `state.json` leaves the text out and is logged;
  - the text now says a rule that blocks something ends only when the person's message names its id.
  - Recorded it in the clone's DECISIONS §9.
  - `./test` in the clone: all seven checks pass, after one ruff format fix.
- **Asked the researcher agent** how a hook can read text Claude wrote earlier in a turn. It reported, with quotes from the hooks docs:
  - the Stop hook gets only the final response;
  - the transcript file's format is undocumented and may lag, and the docs steer hooks away from it;
  - no tool hook gets the text before a call;
  - a `MessageDisplay` event runs per assistant message, with the full text and a turn id in `claude -p` mode, but per batch of lines in an interactive session.
- I have not built the mid-turn reading: it needs a probe of `MessageDisplay` first, and a probe is a run, which needs the person's approval.

**Files changed:** this entry in the repo. In the scratch clone: `nominate.py`, `main.py`, `DECISIONS.md` and a new test file.

**Where it stands:** waiting for the person's approval of the `MessageDisplay` probe.
