**Their words:**

after your current patch is handed over, one more unit in your own clone, tests first: close the two scrubber gaps on the finishing list. a secret after a two character operator under a secret sounding name, and a passphrase after a secret sounding name. a normal rule that only mentions the word password must keep its text, pin that with tests. take both out of the README known limits when it lands, and hand it to slice 3

**What I did:**

- The tag-shapes patch had already been handed over, so I started this unit. Cloned main fresh at `cdb0c4b`.
- Tests first, a new `TwoGapsClosed` class in the scrubber tests. The leak tests failed before the change (18 sub-cases); the mention pins already passed.
  - **Operators:** secrets after `:=`, `==`, `=>`, `!=`, `+=`, `?=` and `===`, in Go, PHP and shell shapes.
  - **Passphrases:** dropped whole after a name ending in a secret word, including one that was cut in part before.
  - **Mention pins:** 17 rules that only mention password, token or secret, or put prose after their colon ("password: never log it", "Database password: read it from the vault…"), keep their text exactly.
  - **Speed:** long word runs and many operators.
- **The operator fix:** `_KEY`'s separator takes the two-character operators and `===`.
- **The passphrase fix:** a new `_passphrase_end` runs after a name that ends in a secret word, when the value isn't quoted. It takes 2 to 8 words of letters, and stops at punctuation, a line end, or a word from a prose list (`_PROSE`: articles, prepositions, auxiliaries, the verbs rules start with). All existing pins still pass, including "token: see the auth docs" and "password: 8 characters minimum".
- Recorded it in DECISIONS §15, with its known gaps and accepted cost. Removed the README's "Two known scrubber gaps" line and ticked the spec item.
- The clone's `./test` passed all seven checks after a lint fix (list literals instead of `str.split`) and a blank-line format fix.
- Started a review stand-in. It is still running.

**Files changed:** this entry only, in this checkout. In the scratch clone: `solution/hooks/nsit/scrub.py`, `tests/test_plugin_scrub.py`, `DECISIONS.md`, `README.md`, `notes/spec.md`.

**Where it stands:** waiting for the review. Then I'll prove the patch on fresh main and hand it to slice 3.
