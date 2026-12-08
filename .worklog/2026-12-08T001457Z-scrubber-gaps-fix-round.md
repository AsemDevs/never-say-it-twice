**Their words:**

yes passphrase B. one fix round, and whatever the fix check finds after that goes in as a known limit. for the arrow and the comparison operators, drop the value only when it is a quoted string if that is a small change, so code like an arrow function with a param named token keeps its text

**What I did:**

- Fix round 1, tests first. The revised tests failed before the change (23 sub-cases).
  - **Passphrase after an assignment:** includes the review's leak shapes: glued digits and symbols, backticks, CRLF, brackets, double spaces, accented words, a number in the middle, a following `OTHER=1` key.
  - **"Name: description" rules keep their text:** the review's eight examples.
  - **Arrows and comparisons:** `token => token.trim()` and the like keep their text.
  - **Known gap:** a passphrase after `:` stays a pinned known gap.
- Code changes:
  - the passphrase is read only after an assignment, not after `:`;
  - a word is anything up to whitespace, a quote, a backtick, a bracket, `,`, `;`, `=` or `:`, never followed by `=` or `:`;
  - gaps may be several spaces or tabs;
  - `=>`, `==`, `===` and `!=` drop only a quoted value. That was one check on the operator, which `_KEY` already captures.
- An existing `.env` table pin then failed: `mysql --password=Str0ngPass99 shop` lost "shop". A tight `=` on a command line is an environment value followed by a command, so I limited the passphrase to spaced assignments.
  - New pins: `PGPASSWORD=… psql shop` keeps the command.
  - A passphrase after a tight `=` is a pinned known gap.
- Rewrote the DECISIONS §15 entry. Added a README Known limits line for a passphrase after `:` or a tight `=`, and updated the spec item's text.
- The clone's `./test` passed all seven checks.
- Started the fix-check stand-in. Per the person, whatever it finds goes in as a known limit, with no further round.

**Files changed:** this entry only, in this checkout. In the scratch clone: `solution/hooks/nsit/scrub.py`, `tests/test_plugin_scrub.py`, `DECISIONS.md`, `README.md`, `notes/spec.md`.

**Where it stands:** waiting for the fix check.
