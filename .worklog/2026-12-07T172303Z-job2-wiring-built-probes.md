# Job 2's wiring: built in a scratch clone, scenarios written, control probes running

**Their words:** "yes job 2 scenario. yes revert after session 1. control arm alone first on every variant."

**What I did:**
- **Before writing, I asked the advisor.** Its points:
  - ended rules need a context line;
  - rule ids reach Claude only through ask lines;
  - the taught end-tag form must be the one the parser reads;
  - keep an anchor only when it is there at keep time;
  - ask the person who may end a guarded rule;
  - add the `until`/`anchor` ask only on duration words;
  - split slice 1's three leftover items into their own unit.
- **Messages with the other session about its `between` step:**
  - it confirmed the op shapes;
  - it agreed to add `"may_match_nothing": true` to `replace`, since after the restore a session 2 that writes `/orders/` leaves nothing to replace;
  - it pushed the step as `ac3c2b4`;
  - its review notes that graders must read a session's work from `session_end`.
- **The wiring**, in a new scratch clone of main with the job 2 modules applied, now on `ac3c2b4`. I wrote the tests first in `tests/test_plugin_ending.py` and saw all of them fail except three that pin current behaviour. Then:
  - `tags.py`: the `<nsit end="rN"></nsit>` tag.
  - Stop:
    - an end tag retires an unguarded rule, with this turn's words as the why;
    - it never ends a guarded rule (pending the person's call);
    - an anchor is kept only when it's there now, and an end already met is left off.
  - SessionStart:
    - rules whose end has come, or whose anchor is gone, retire through job 4's path, and Claude is told;
    - anchors that moved follow the code;
    - ends the plugin can't check are asked about, with the rule's id and text;
    - stale `CLAUDE.md` lines are named and kept in `state.json`.
  - After an Edit or Write: a moved anchor moves at once. A gone one only brings a context line, and the rule ends at the next start.
  - The reminder asks for `until=` and `anchor=` only when the prompt has duration words, so every other job's reminder is unchanged.
  - `hooks.json` runs PostToolUse on file tools too, and a test for that is updated.
  - `./test` passed all seven checks.
- **Eval files:**
  - `orders-cutover` copied from the staged folder;
  - a new `pyproj-stale` template: the runner moved to `scripts/` and a `CLAUDE.md` naming the old path. The moved runner passes its 5 tests;
  - `job2-expiry.json`: the restore after session 1, and `may_match_nothing` on the `replace` ops;
  - `job2-stale-claude-md.json`.
  - Dry runs of probe copies were accepted.
- **Probe runs:** started the control-arm probes of variants c and d, on `claude-sonnet-5-5`, under the person's approval. Each uses a scratch copy that names an existing grader, because the job 2 graders come after the probe.

**Files changed:** none in the repo (this entry only). In the scratch folder's wiring clone: `main.py`, `nominate.py`, `store.py`, `tags.py`, `expiry.py`, `hooks.json`, the expiry, hooks and new ending tests, the two templates and the two scenario files. In the scratch folder: the two probe scenario copies.

**Where it stands:** not finished. Still to come:
- the two probes' results;
- the graders;
- the control runs, then the plugin runs;
- the review;
- the patch.

Waiting on the person for who may end a guarded rule, and on the other session's `may_match_nothing` sha.
