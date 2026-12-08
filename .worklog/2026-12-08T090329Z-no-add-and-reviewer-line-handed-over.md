**Their words:**

yes reviewer line

**What I did:**

- The review stand-in on the no-add tag fix found nothing open. It reproduced its checks against main: no bypass, and speed unchanged. It left three notes, recorded in the hand-over README and not acted on:
  - a rule text that quotes a no-add tag;
  - prose that quotes one gets an ask;
  - `has_tag` is true for one.

  Each matches how a quoted `<nsit add …>` already behaves.
- Merged the approved reviewer line into the existing scrubber sentence in `.claude/agents/reviewer.md`, in a fresh clone of main at `a6776e1`, rather than adding a new line.
- In that clone, `./test` passed with the reviewer line alone, and again with the no-add patch applied on top.
- Saved both patches with READMEs in the trials folder (`no-add-tag` and `reviewer-line`), and sent both to the slice 3 session to land.

**Files changed:** this entry only, in this checkout. In the scratch clones: `.claude/agents/reviewer.md`, and the no-add files listed in the last entry. In the trials folder: `no-add-tag/no-add-tag.patch`, `no-add-tag/README.md`, `reviewer-line/reviewer-line.patch` and `reviewer-line/README.md`.

**Where it stands:** handed over. The slice 3 session lands both.
