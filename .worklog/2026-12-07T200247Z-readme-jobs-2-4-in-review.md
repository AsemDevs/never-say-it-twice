**Their words:**

it was your speed test, slice 3 is loosening the bounds, no note needed. no job 1 source run. next unit: the README parts for jobs 2 to 4 as a patch, what each job does and what it writes where, checked against the code on main. tell slice 3 you have it so it does not write them too

**What I did:**

- Told the slice 3 session this unit is mine, and passed on the person's two other calls word for word.
  - It confirmed it won't write these parts.
  - It said the `.env` unit it is landing adds its own rule: a guard or scope the scrubber would change is refused. It suggested the job 6 and Secrets parts may want a line on that.
  - It will wait for its own person to say the escape call there.
- Cloned main fresh (`5cd7f8e`) and read the job 2 to 4 code: `main.py` in full, and the parts of `expiry.py`, `handwritten.py`, `lessons.py`, `store.py`, `tags.py` and `nominate.py` the README describes. Also read the eval results in `evals/README.md`: job 3 is measured, and jobs 2 and 4 have no recorded results yet.
- Rewrote the README's parts for jobs 2 to 4:
  - the status banner and the three table rows;
  - three "How it works" sections: when a rule ends, task and moment rules, and learning from a failed command;
  - the files they write (`tasks.md`, `retired.md`, the wider `state.json`, the session files);
  - the network line (local read-only git);
  - the Known limits;
  - two stale promises that job 2 would bring a notice and a cleanup, which it didn't.
- Ticked the three README items in the spec. The clone's `./test` passed all seven checks.
- Started a fresh reviewer stand-in to check every claim against the code. It is still running.

**Files changed:** this entry only, in this checkout. In the scratch clone: `README.md`, `notes/spec.md`.

**Where it stands:** waiting for the review stand-in.
