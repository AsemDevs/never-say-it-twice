**Their words:**

send spec patch. then prepare the comments only pass over solution and tests as a patch: take out dates, section signs, "the person" and review history, keep what explains the code. proof: every file compiles to the same bytecode with docstrings stripped, before and after. it lands after the full set, because code is on hold

**What I did:**

- I sent spec-docs.patch (sha256 `9882965c…`, on `6f7dbd6`) to the landing session, and told it the comments pass comes later, after the full set.
- Comments pass, in a fresh clone of `6f7dbd6`, with an untouched second clone as the base.
  - I wrote same_bytecode.py in the scratch folder. It strips docstrings from the AST, compiles every .py under solution/ and tests/, and compares code objects without line numbers. On two identical trees it reports the same.
  - On a small control it passes a comment-and-docstring edit and catches a changed string.
  - About 900 marked lines across 50 files. I started four general-purpose agents on disjoint files of the clone: main.py; the other plugin modules; ten big test files; the remaining tests. Each was briefed with the rules: comments and docstrings only, the Edit tool only, run the proof, ruff format. They are running.

**Files changed:** this entry. In the scratch folder: same_bytecode.py and the control trees. The comments clone is being edited by the agents.

**Where it stands:** not finished. Waiting for the four agents; then the proof over the whole tree, `./test`, a check for markers left, and the patch.
