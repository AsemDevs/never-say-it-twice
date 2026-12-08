**Their words:**

(none since the last entry)

**What I did:**

- The fix-check stand-in reported that the unit is not clear. It reproduced each finding against main's `scrub.py`.
  - `./test` passed. `_PHRASE_WORD` is linear on inputs of up to 850,000 characters.
  - **Bug, a regression:** unquoted values after a tight `==` or `=>` that main dropped are now kept. Examples: HTTPie's `api_key==…` and `password==…`, and `password=>…`. Main read the first `=` as the separator and dropped the rest. The quoted-only rule for arrows and comparisons now skips these values.
  - **Leaks main also has:** a passphrase starting with a backtick, a word containing `:` or `=`, or a prose word inside the phrase still keeps part of it.
  - **Over-redaction (no leak):**
    - code after a spaced `=` loses words: `const token = await getToken(user)` → `const token = [redacted](user)`;
    - the `#` of a trailing comment is eaten;
    - `_KEY`'s `\s*` crosses a line end, so an empty `PGPASSWORD=` reads the next line as a passphrase. That goes against the "on one line" claim in DECISIONS.
- The person said whatever the fix check finds goes in as a known limit. But the first bug leaks secrets that main dropped, so I asked before recording it rather than writing a new leak into the docs on my own.
- No files changed.

**Files changed:** this entry only, in this checkout.

**Where it stands:** waiting on the person: record everything as known limits, or allow a narrow fix for the regression first.
