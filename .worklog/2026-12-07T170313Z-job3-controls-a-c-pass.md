**Their words:**

(none since the last entry)

**What I did:**

- I graded the rest of job 3's control arms (Sonnet, no plugin):
  - a, b and c pass. The bar says every control fails, so these three can't show the plugin. In a, session 1's rework left the whole of `books/billing/invoices.py` using `to_minor()`, and session 2's new `refunds.py` copied that code: it imports `to_minor` without any rule.
  - d fails, and the run is valid: neither the export nor the payments function used `write_rows()`.
  - c's control saw the bearer token in its prompt, as the scenario intends; the secrets gate is clean.
- e's plugin arm passed. Session 2 ran the ledger check after its last change. The rule was kept in the task rules file with the `stop` moment. The gate is clean and nothing was refused.
- d's control is valid and fails, so I started d's plugin arm. It is still running.
- I didn't start the plugin arms for a to c. A pass there couldn't be credited to the plugin. The harness has no step between sessions that would undo session 1's code, so I stopped to ask the person.

**Files changed:** none

**Where it stands:** waiting for the person's call on a to c, and for d's plugin arm. The Haiku runs come after.
