**Their words:**

(none since the last entry)

**What I did:**

- The fix-check reviewer's real report found two new bugs, one from each fix. It found both by reading and reproduced neither:
  - **Fix 2 is too narrow:** hex secrets joined with `-` or `_` (UUID-shaped keys, `<32 hex>-us21`, `key-<32 hex>`) go only to the vowel test, and about half get through.
  - **Fix 1 is too broad:** judging a whole `/` or `.` run redacts ordinary .NET and Swift paths (`src/MyCompany.Api.V2/Controllers/**` scores 0.31). That includes the scope globs the store scrubs, so a scoped rule could get `paths: "[redacted]**"` and never load.
  - Nits: the test helper's `has` parameter does nothing; base64url miss rates are unmeasured; 0.3 has thin margins on both sides.
  - It confirmed by reading that `_URL_CREDENTIALS` is quadratic on long dotted runs. That's older than this unit.
- That is the second failed round on the same problem, so I stopped, as CLAUDE.md says. Nothing was changed after the report, nothing is committed, and the unit stays staged.

**Files changed:** none in this step. The scrubber unit stays staged and uncommitted: `solution/hooks/nsit/scrub.py`, `tests/test_plugin_scrub.py`, `tests/test_plugin_hooks.py`, `tests/plugin_support.py`, `DECISIONS.md`.

**Where it stands:** blocked. I'm waiting for the person to choose how the scrubber should handle bare values.
