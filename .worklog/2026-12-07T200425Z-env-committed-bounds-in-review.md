**Their words:**

(none since the last entry)

**What I did:**

- The `.env` fix check reported nothing open and recorded its verdict. Its notes:
  - a lesson guard made from a command that was already scrubbed can still hold `[redacted]` and block nothing;
  - a refused scope reaches only the log, so the person isn't told.
- I committed the `.env` unit as `bd53965` (`./test` and `git commit` exit 0). It isn't pushed yet: the person said to push after the speed bounds are loosened. Fix rounds: 1. Escapes: none.
- Speed bounds: I timed the tests here and raised six bounds in `tests/test_plugin_scrub.py` to about five times the local time or more, each under its recorded slow-shape time. The flag/curl test went from 1.0 to 4.0 s (0.6 s here, its slow shape 15 s). A class docstring states the rule. `./test` passed. I started one reviewer. It is still running.

**Files changed:** `bd53965` (the `.env` unit, local). Uncommitted: `tests/test_plugin_scrub.py`.

**Where it stands:** waiting for the bounds reviewer. Then commit, push both, and read CI.
