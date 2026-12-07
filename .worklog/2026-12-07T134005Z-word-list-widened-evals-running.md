## Their words

(no new message since my last entry)

## What I did

- The `check.yml` reviewer reported nothing open. I committed `aa2301e`, pushed, and CI passed on the full sha: the `ci` run 47832401401 and the first `check` run on a push, 47832401410.
- The blind writer returned 40 corrections and 40 plain tasks. I copied them into a new `tests/test_plugin_nominate_fresh.py`, split odd (dev) and even (test).
- I measured only the dev half first: 6 misses and 1 task hit (`actually`, an old word). From those misses I added these general classes to `nominate.py`:
  - undoing tied to that/this/it or "back";
  - "leave … alone" and "off limits";
  - "only use", "we only" and "stick to/with";
  - "you" + an action verb from a fixed list;
  - negations written without the apostrophe;
  - "ugh".
- Measured after the choice:
  - dev half 14 → 19 of 20 corrections;
  - test half, measured once after the choice, 12 → 16 of 20;
  - task false hits unchanged (1 and 2 of 20, all on older words);
  - the old held-out set unchanged.
  - I got the "before" numbers by stashing `nominate.py` briefly.
- Pinned the results. Added the person's four phrasings, and tasks near the new words that must not hit, to the unit tests. `./test` passes.
- DECISIONS records the widening and its measure, and why job 6 c's rerun isn't independent evidence. The README's Known limits line has the new numbers.
- Started the reruns the person allowed, in the background: job 1 variants a to c and job 6 variants a to c, plugin arm, `claude-sonnet-5-5`. Results go to the ignored `evals/results/`.

## Files changed

solution/hooks/nsit/nominate.py, tests/test_plugin_nominate.py, tests/test_plugin_nominate_fresh.py (new), DECISIONS.md, README.md

## Where it stands

Not finished: waiting for the six eval runs, then grading, the results rows, the reviewer, commit and push.
