**Their words:**

land the cue stems after your review, the plugin patch and the grader patch both

keep shell commands simple, one step per call, no loops or long quoted chains, so they do not stop on a permission prompt

**What I did:**

- The scrubber reviewer reported nothing open: it found no value main drops that this tree keeps. Its notes:
  1. A tight `!==` is in fact dropped, though the docs say `!==` isn't read; only the spaced form is kept.
  2. The new speed test uses a 2.0 s wall-clock bound.
- I committed the scrubber as `a6776e1` (`./test` and `git commit` exit 0), pushed, and dropped its old stash. CI's `ci` (48024539788) and `check` (48024539782) both succeeded.
- Applied the replace-form patch (sha 0a8bb570…, clean). `./test` passed and `./check` has no FAIL. I started a reviewer; it is still running.
- Took the person's two calls: the cue stems, both the plugin and the grader patch, land after my review; and shell commands stay one simple step per call. I briefed the reviewer with the second.

**Files changed:** `a6776e1` (`scrub.py`, its tests, `DECISIONS.md`, `README.md`, `notes/spec.md`). Uncommitted: the replace-form patch.

**Where it stands:** waiting for the replace-form reviewer. Queue: the narrowed verb list, then the cue stems, both to land after review.
