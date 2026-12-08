**Their words:**

yes land own-parts r3

**What I did:**

- Own-parts r3:
  - I widened its known limit in DECISIONS and the module docstring: a path split by a substitution or `$'…'` quoting gets past.
  - Main had moved to `589dfce`, so I moved the scratch clone onto it. The work re-applied cleanly, and `./test` passed 6 of 7 (the git-hooks check can't pass in a clone).
  - I cut own-parts/own-parts-r3-on-589dfce.patch in the shared trials folder (sha256 500ffaac…31e84). It applies to the live checkout.
  - I sent it by message to the slice 3 session. Slice 3 replied that it goes in its batch 2, after batch 1 (which has the docs lines) is pushed. It also said the edit-guard pre-check isn't on tonight's list and will need the person's word in its pane.
- Edit-guard pre-check (the person's next unit), in the same scratch clone, on top of a local scratch commit of own-parts r3 that is never pushed:
  - I asked the advisor for a review of my plan. It said to keep the after-call check as the fallback for whatever the pre-check can't read, to list writers rather than looks, to keep redirect targets apart from words, to keep the after-call check quiet when a grant was used, and to weight the tests toward reads that must pass.
  - Refactor first, as its own local commit: the own-files scanner keeps redirect targets apart from a stage's words. `./test` passed 6 of 7 before and after.
  - Tests first. I added three tests to test_plugin_shell_watch.py:
    - 25 plain writes refused before the call, including the person's `mkdir` plus `cat > … <<'EOF'`, and one run from a subfolder;
    - 24 reads that must go through;
    - a grant used once and not told after.
    The new tests failed (27 failing cases, all of them writes going through), and the reads test passed from the start.
  - I moved seven existing after-call tests to commands the pre-check doesn't read (`sh -c '…'`, `sh gen.sh`), so they still test the after-call check.
  - Code:
    - a lenient mode in the scanner (here-documents, line breaks, `$…` and backticks as unknown text, comments, `&`, parentheses); the strict own-files mode is unchanged;
    - a new module, shellwrite.py, that judges writes by a short list;
    - in main.py, the guard loop also asks shellwrite, and a grant used before the call is left out of the after-call listing.
  - Docs: the guards.py docstring, the shell-watch test docstring, the README guard bullet and known-limits line, and DECISIONS. A new point records the person's call and that the command is now read for this case, with the 7 Dec point marked as replaced.
  - `./test` passes 6 of 7. The guard and shell-watch tests pass on Python 3.9.6.
- I started a general-purpose agent, briefed with `reviewer.md` and the person's bar quoted word for word, for this unit's full review. It's still running; I don't have its result.

**Files changed:** this entry. Outside the repo: the scratch clone and the own-parts r3 patch in the shared trials folder.

**Where it stands:** own-parts r3 is with slice 3 (batch 2). The edit-guard pre-check is waiting on its review. Its patch goes to slice 3 after that, and it needs the person's word in the slice 3 pane.
