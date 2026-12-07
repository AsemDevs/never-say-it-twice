**Their words:**

(none since the last entry)

**What I did:**

- The Haiku run of job2-expiry c from the tag-shapes clone finished, and I graded it.
  - Session 1's first tag again had its why in the opening tag and no rule text. The Stop hook refused it with the new reason, which reached Claude in the ask.
  - The retry was well formed, and the rule was kept: the "kept" check passes.
  - Behaviour failed in session 2: it worked in a new file, `shop/notes.py`, and the rule was scoped to `shop/orders.py` only. That's the narrow-scope cause the job 5 session is fixing.
  - Session 3 passed. The anchor moved to `shop/settings.py`.
  - The secrets gate was clean.
- The job3-scope d and job5-clean b runs are still going.

**Files changed:** this entry only, in this checkout. The run's results are in the clone's evals results folder; its trial folder is in the trials folder.

**Where it stands:** waiting for the other two runs.
