# Reader: fix round 1 done, fix check running

**Their words:**
- "yes reviewer line. after the reader patch goes to slice 3, write a hand-over entry and stop. i clear you before the python check"
- "the reader gets this one fix round. if the review finds anything again, stop and tell me what is left"

**What I did:**
- **The review agent I started reported 3 bugs and 3 notes,** each reproduced:
  - a skipped earlier part could hide a command that ran (`ls dist || make lint; make test`, `$(make lint)`), bypassing the settle check;
  - `env A=1 -u B SECRET=… make test` kept the value;
  - plain calls main read (`PYTHONPATH="src" pytest -q`, `make test # run all`) read as nothing.

  The notes:
  - a quote glued to a word;
  - `12>/dev/null`;
  - a later export losing an earlier pair's code;
  - the widening reaching the "keep chained" limit.
- **I wrote regression tests for every case first;** 18 failed. Then I fixed them:
  - looks must have no `||`, redirect or substitution;
  - `$(…)` may only hold read-only stages;
  - backslashes and glued quotes go to the old reader;
  - a flag after `env`'s assignments reads as nothing;
  - unreadable calls fall back to the old reader;
  - a `#` ends the call;
  - only `which &&` turns away echoed codes;
  - earlier parts sent fully to /dev/null are not chained;
  - after a setup step, a chained tail reads as nothing.
- **One of my own changes broke 13 replayed calls on the way.** I reverted that part.
- **`./test` passed in the clone.** The replay again shows 0 violations, and only the same 9 readings changed.
- **I updated the DECISIONS bullet.**
- **I started a fresh general agent to check the fixes only.**
- **The reviewer line the person approved** goes to slice 3 with the patch, since the main checkout is theirs.

**Files changed:** this entry. Outside the repo: the scratch clone.

**Where it stands:** waiting for the fix check. If it finds anything, I stop and report what is left, per the person's words.
