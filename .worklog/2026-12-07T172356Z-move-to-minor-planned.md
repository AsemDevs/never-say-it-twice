**Their words:**

> neither. the helper is too easy to find: session 2 reads books/money.py in every run and uses it unprompted about half the time. move to_minor somewhere a billing task would not look and out of the template readme, same rule, then controls first again for a to c.

**What I did:**

- I read the ledger template (README, `books/money.py`, its test) and checked what pins it. No test pins the template. Only the spec, the scenario's `about` and e's first prompt name `books/money.py`.
- My plan (*mine*, to record in DECISIONS):
  - move `to_minor()` and `from_minor()` to `books/importer/money.py`, so the corrections' words "money.to_minor()" stay exactly as they are (the same rule);
  - drop `books/money.py` and its README line;
  - rename the template's test to `tests/test_importer.py`;
  - add a test that the helper is only there and that the README doesn't name it.
- A reviewer is still running on "may match nothing", so I've changed nothing yet.

**Files changed:** none

**Where it stands:** waiting for the reviewer. Then come that unit's commit, the template move as its own unit, and a to c without the plugin again.
