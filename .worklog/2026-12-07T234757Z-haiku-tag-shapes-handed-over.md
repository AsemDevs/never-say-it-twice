**Their words:**

(none since the last entry)

**What I did:**

- The review stand-in on the new refusal found nothing open, from a probe:
  - every no-rule-text shape gets it, and other mistakes don't;
  - no tag words reach the log or the ask;
  - nothing refused before is kept now;
  - the new code adds under 0.1 s at 100,000 characters.
- Its three notes, left as they are and listed in the hand-over:
  - a `replace=` tag is shown the `add` form;
  - a `>` inside a quoted why falls back to the old reason;
  - an empty `rule=""` gets the new reason.
- Main had moved to `58e72d8`, which holds the job 5 session's reminder fix (`febd6fe`). Rebased on a fresh clone. The one conflict in `tags.py` was `has_tag` and `_why_without_rule` added in the same place; I kept both.
- `./test` passed all seven checks on that clone, and again on a second fresh clone with the saved patch applied.
- Saved the patch with a README in the trials folder's `haiku-tag-shapes` folder, and sent it to the slice 3 session to land. I told it the merged file has had no review of its own.

**Files changed:** this entry only, in this checkout. In the trials folder: `haiku-tag-shapes/haiku-tag-shapes.patch` and `haiku-tag-shapes/README.md`.

**Where it stands:** handed over. The slice 3 session lands it.
