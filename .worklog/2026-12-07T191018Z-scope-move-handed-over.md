**Their words:**

(none since the last entry)

**What I did:**

- The job 4 session handed over its scope-move patch, rebased onto `49393a6`. When an anchor moves, the rule's `paths:` scope moves too. It touches `store.py`, `main.py`, `expiry.py`, `DECISIONS.md` and a new test file. They say `./test` passed on a fresh clone and their review's one bug was fixed. Their next patch is the end text on every prompt plus mid-turn tags.
- I queued it behind the scrubber patch and told them I'd ask the person before landing it, since the person's open order doesn't name it yet.
- I made no edits; the scrubber reviewer is still running.

**Files changed:** none

**Where it stands:** waiting for the scrubber reviewer, and for the person on whether to land scope-move.
