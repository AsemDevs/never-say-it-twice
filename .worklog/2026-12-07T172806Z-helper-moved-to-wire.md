**Their words:**

> don't keep the name money for the moved file. session 2 globs books and opens money.py by its name. pick a name a billing task would not open, and change the correction wording to match.

**What I did:**

- The reviewer on "may match nothing" reported nothing open, with two notes:
  - `move_line` compares `from` and `to` with case kept;
  - a folder restore refuses a folder holding any outside link, although `rmtree` wouldn't follow it.
- I committed it as `8327755` (`./test` and `git commit` exit 0) and pushed. CI's `check` (47878514639) and `ci` (47878514528) both succeeded. I sent the sha to the job 4 session.
- I moved job 3's helper as the person asked, first to `books/importer/money.py`. On their message, I renamed it to `books/importer/wire.py`, so no file in the template is named for money.
- Other template changes:
  - a to c's corrections now say `importer.wire.to_minor()`; the rest of the wording is unchanged;
  - `books/money.py` and its README line are gone;
  - the template's tests are now `tests/test_importer.py`;
  - running the template's tests had left `__pycache__` folders in the template, and I removed those.
- A new test pins the change: the helper is only in `wire.py` and its test, no file name mentions money, and the README names none of it.
- Spec and DECISIONS are updated, with the person's two calls. My choices are marked *mine*: the name `wire`, and that e and d's earlier runs were on the earlier template.
- `./test` passed (exit 0). I started one reviewer. It is still running; I have no result yet.

**Files changed:** `evals/projects/ledger/` (README, `books/importer/__init__.py` and `wire.py`, `tests/test_importer.py`), `evals/scenarios/job3-scope.json`, `tests/test_evals_run.py`, `notes/spec.md`, `DECISIONS.md`

**Where it stands:** waiting for the reviewer. Then commit and push, and a to c without the plugin again.
