**Their words:**

(none since the last entry)

**What I did:**

- The reviewer's real report found two bugs, both by reading:
  1. my anchor change scrubbed the text after `::` on its own, so it lost the `:` context. A base64 key with `/`, a base64url key, a dotted key or a value of 20 to 23 characters there would have been kept raw in `state.json`;
  2. `project.md`'s pointer still ran each glob through the bare pass, so a glob like `Ec2InstanceS3BucketMigratorV2*` showed as `[redacted]*` there.
  It also listed five nits, which I recorded and did not fix: the hook test puts the bare token after `Remember: `, so the `:` pass catches it anyway; `bare_token` comes from the shared random source, so test order could rarely change it; two near-identical lookbehind character sets; one test name built three times; §15 (a)'s wording is a little looser than the code (`+`, `=` padding, a letter needed).
- Fix round 1: the anchor is scrubbed whole again without the bare pass, then only the text after `::` gets the bare pass; the pointer formats globs with `bare=False`. Regression tests: an anchor's literal after `::` (base64 with `/`, base64url, dotted) is still dropped; the store test now checks the pointer line names the glob as given. DECISIONS §15 (c) says both.
- `./test` passed. I'm starting a fresh reviewer to check only these fixes, and waiting for its real report.

**Files changed:** `solution/hooks/nsit/scrub.py`, `solution/hooks/nsit/store.py`, `tests/test_plugin_scrub.py`, `tests/test_plugin_store.py`, `DECISIONS.md`.

**Where it stands:** not finished, waiting for the fix check. This is the one allowed fix round; if the fix check finds more bugs, I stop and report.
