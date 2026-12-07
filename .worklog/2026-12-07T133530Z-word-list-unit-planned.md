## Their words

before job 3, a small unit: i think the correction word list is too narrow. things like leave that alone, revert that, only use x, stick to x don't trigger it. find what it misses and fix it the cheapest way that holds. you can rerun job 1 and job 6 to check.

## What I did

- Read the word list (`nominate.py`), its held-out test, and DECISIONS' "Word list" section. That section says the list is frozen and never tuned to an eval scenario, and that job 6 c's miss ("Hmm, revert that and leave shop/platform/ alone") was a finding, not a reason to add words. The person's message changes that.
- So that the new words aren't tuned to the evals or to the old held-out set, I started a `general-purpose` agent to write a fresh set blind, with no tools: 40 corrections and 40 plain tasks. My plan:
  - pick the cheapest additions from half of the set;
  - measure them on the untouched other half, and check the old held-out set's tasks still don't hit;
  - then rerun job 1 and job 6 (plugin arms), as the person allowed.
- No repo changes for this unit yet: the `check.yml` unit's reviewer is still running.

## Files changed

none (this entry only)

## Where it stands

Not finished: waiting for the `check.yml` reviewer and the blind prompt set.
