**Their words:** new unit from the spec's open list, no behaviour change, touch nothing under solution. work only in a clone in your scratchpad: never edit, run ./test or commit in this checkout, only slice 3 commits. first: make the eval results in the repo carry no transcripts, cost fields or trial paths. review, then patch and sha to slice 3. second, only after i say the code patches have landed: reword test comments that cite eval variants or dates so they read without our evals

**What I did:**
- Found that no eval results are committed yet (`evals/results/` is gitignored); the scored 8 Dec runs (130, graded) sit in the shared trials folder's `grades-8dec/`.
- In a clone in my scratchpad, on `3751c87`, I wrote `evals/export_results.py`: one record per graded run from a list of kept fields; it leaves out transcripts (turn streams, the reply and written file a grade quotes), snapshots, prompt notes, cost and budget fields, session ids, stderr, other installed plugins and absolute paths (trial paths made relative), and stops with nothing written if a record still holds one.
- Exported `evals/graded/6f7dbd6.jsonl` (118 runs) and `evals/graded/6e73aa8.jsonl` (12); a grep for paths, cost, budget and session fields found only rule text about `process.stderr`.
- Added `tests/test_evals_export.py` (9 tests, passing) and doc lines in `evals/README.md`, `notes/spec.md` (box ticked) and DECISIONS (*mine*).
- Started the clone's `./test` in the background and a general-purpose reviewer on the clone; both still running. Nothing in this checkout changed except this entry.

**Files changed:** in the scratchpad clone only: `evals/export_results.py`, `evals/graded/6f7dbd6.jsonl`, `evals/graded/6e73aa8.jsonl`, `tests/test_evals_export.py`, `evals/README.md`, `notes/spec.md`, `DECISIONS.md`. In this checkout: this entry.

**Where it stands:** not finished: waiting on `./test` in the clone and the review; then the patch and its sha256 go to slice 3. The test comments half waits for the person's word that the code patches landed.
