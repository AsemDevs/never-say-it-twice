**Their words:**

(none since the last entry)

**What I did:**

- The guard-forms landing review (a real reviewer here) found 2 bugs, by reading:
  1. A regression from main: an absolute path into the project (`Edit(/home/u/proj/vendor/**)`) is kept as a guard that matches nothing, and nothing is told back. Main refused it and asked.
  2. Lists joined by `;`, `and`, `|` or `or`, or naming Glob, Grep or WebFetch, are still kept as one dead pattern, against the new DECISIONS line.
- Its notes:
  - the "two rare known limits in the README" are written nowhere;
  - the `on_stop` rebase checks out;
  - `twice` now also fires on a refused guard tag.
- I stashed the patch (the tree is back on `a6ab55b`) and sent it back to the finishing session for round 1. If I've been cleared by then, it goes to whichever session takes over.

**Files changed:** none.

**Where it stands:** waiting for the spoken-secrets stand-in. Guard forms is back for round 1, so the person's "after those two land" can't be met by guard forms in this session yet.
