**Their words:**

(none since the last entry; this follows the scrubber unit's first review)

**What I did:**

- The first reviewer of the scrubber unit reported one bug and five nits, and didn't run its verdict.
- **The bug:** the backslash-path exception guarded only against `\n`, `\r` and `\t`. A token glued between two other escapes was kept, where before the unit it was dropped:
  - `"` (a .NET or Gson escaped quote), and `=…&`;
  - `\x22` (nginx);
  - `\b` or `\f` before hex.
- **The nits, recorded, not fixed:**
  - `_LAST_WORD.search` is quadratic on a very long anchor path;
  - `api_key ::` with a space before `::` keeps the value;
  - a secret-named path with an extension (`secrets/api_key.txt::…`) keeps the value, as it did before the split;
  - the same early return appears in three callbacks;
  - §15 (b) and (c2) read as conflicting, and "first 8+ characters" is looser than the code.
- **Fix round 1:**
  - **Tests first:** I added the escape cases (`"`, `=…&`, `\x22`, `\b`, `\f`, `\a`, `\e`, `\v`, `\U…`, `\N{…}`) to the guard test, and they failed.
  - **The fix:** a match starting with any of the letters a, b, e, f, n, r, t, u, v, x, N or U is judged as before.
  - **Its cost:** a hex or UUID folder starting with a, b, e or f is now redacted too. My own Windows-path test caught that. The cost is pinned in a test, the path test's folders now start with a digit, and DECISIONS §15 says so.
  - `./test` passed.
- I started a fresh reviewer to check only this fix. It is running, and I have no result yet.

**Files changed:** `solution/hooks/nsit/scrub.py`, `tests/test_plugin_scrub.py`, `DECISIONS.md` (all unstaged, in review), this entry.

**Where it stands:** waiting for the fix check. If it finds a bug, that is the second failed round on this problem, so I stop and report.
