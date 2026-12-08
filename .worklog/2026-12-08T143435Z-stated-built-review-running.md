**Their words:**

(none since the last entry)

**What I did:**

- The set agent returned 40 stated conventions and 40 plain tasks. It copied the person's three examples as A1 to A3, so those aren't blind.
- I chose `_STATED` phrases in nominate.py from the dev half's misses only: correction, for future reference, just so you know, go/live/belong in, is/are stored/formatted/… in, case styles, is called, this repo is on/uses, we're on, and we + build verb + preposition. I refined two from dev-half misses, then measured the test half once.
- I measured main with a scratch script: it hits none of the 40 conventions and one task. With the change:
  - dev half: 18 of 20;
  - test half: 13 of 20 (12 of 19 without the copied A2);
  - tasks hit by mistake: test half 2 of 20, main 1 (new: "just so you know, I merged your PR");
  - the fresh and held-out sets, and the eval-scenario pins: unchanged.
- I pinned the numbers in tests/test_plugin_nominate_stated.py and recorded them in DECISIONS.md. `./test` in the clone passes six of seven checks.
- I wrote stated.patch (sha256 `78bfb165…`) in the shared trials folder and started a review stand-in. It is running.

**Files changed:** this entry. In the scratch clone: nominate.py, two test files, DECISIONS.md. In the scratch folder: baseline_stated.py. In the shared trials folder: stated.patch.

**Where it stands:** not finished. Waiting for the review stand-in. The person hasn't answered on screen run 3.
