**Their words:**

read notes/handoff.md and rebuild the scrubber unit, narrow, from the stash

**What I did:**

- I read the handoff, ran `./test` (passed), and read the stash's diff without popping it. The stash also held an earlier work-log entry; that entry is already in HEAD, so nothing needed restoring.
- I checked that job 1 variant c's token is 32 letters and digits, so the narrow rule covers it.
- I rebuilt the bare pass in `scrub.py`, narrow, (a) to (d):
  - (a) only a run of 24+ letters and digits with no `/`, `.`, `-` or `_` in it or next to it is judged: `_looks_random`, or digits in 3+ separate runs;
  - (b) a UUID, and 24+ hex with an optional short prefix or suffix, dropped by shape alone (also after `=` or `:`);
  - (c) `scrub(text, bare=False)` for scope globs in the store and for an anchor's path; the anchor's text after `::` still gets the full scrub;
  - (d) the gap is measured and pinned: out of 500 values standing alone, 242 base64 keys of 40 and 389 base64url keys of 43 get through, and dotted keys always do; 18 alphanumeric tokens of 24, 1 of 32, no hex-with-suffix or UUID.
- From the stash I reused the sentence shapes, the KEEP cases, the `bare_token` fake (last in the shared fakes), the hook test that puts it first, and the speed cases. I left out v2's `/` and `.` branch and the helper parameter that did nothing.
- New tests: hex and UUIDs inside paths and URLs survive; globs and anchor paths skip the pass, both in the scrubber and at the store's save; known gaps pinned; a git sha in prose (also with a short prefix) pinned as an accepted cost.
- DECISIONS: §15's new bullets; the §2 line; e's run with Bash allowed recorded as dropped; the secrets-gate note that c failed and the scrubber now drops such a value.
- `./test` passed. I started a fresh reviewer and I'm waiting for its real report.

**Files changed:** `solution/hooks/nsit/scrub.py`, `solution/hooks/nsit/store.py`, `tests/test_plugin_scrub.py`, `tests/test_plugin_store.py`, `tests/test_plugin_hooks.py`, `tests/plugin_support.py`, `DECISIONS.md`.

**Where it stands:** not finished, waiting for the reviewer. Then commit, ask to push, check CI, then ask before rerunning c once. The stash stays until the person says to drop it.
