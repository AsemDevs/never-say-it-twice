**Their words:**

> before i clear this session, is there anything a fresh session would need that isn't in DECISIONS.md or the work log? if so add it to DECISIONS.md and commit, otherwise just say none.

**What I did:**

- I checked what this session knows that isn't written down. Three things were missing: how they want us to work, the order to build in, and the test-harness gotchas.
- I added a "For the next session" section to the end of DECISIONS.md:
  - **Working agreements:** commit straight to main with linear history; ask before changing things when told to wait; decide details rather than run more rounds; run tests on Opus under the shared users folder with the profile from the environment; describe locations in words in the log.
  - **Build order:** seven steps mapped to the decision sections, with the deadline.
  - **Harness notes:** tmux and the profile variable; the profile's default auto mode; the `--allowedTools` argument order; quoting the plugin root; the launcher's background-kill details; which fields each hook receives; that denied calls fire no post-tool event; where plugin data lives; the two places memory loading differs.
- I committed DECISIONS.md and this entry to main.

**Files changed:** DECISIONS.md

**Where it stands:** Done and committed on main. Nothing is pushed. A fresh session can start from DECISIONS.md and the work log.
