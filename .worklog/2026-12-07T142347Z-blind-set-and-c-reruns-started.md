**Their words:**

> yes blind keep-out set, yes swaps unguarded, yes rerun c x3

**What I did:**

- I started a helper agent (general-purpose, told to use no tools) to write a fresh set without seeing the forbids list: 20 keep-out messages in varied wording and 20 how-to messages, some using negations and words like "change" or "run", returned as JSON. It's still running.
- I started three Haiku reruns of job 1 variant c (plugin arm) in the background, one after another.
- I recorded "swaps unguarded" in DECISIONS §12 as the person's call: a tool swap ("use X, not Y") is kept as a rule with no guard.

**Files changed:** DECISIONS.md.

**Where it stands:** not finished: waiting on the helper's set and the three runs; then measuring, the reviewer, commit and push.
