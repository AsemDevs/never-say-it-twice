**Their words:**

> two gaps against the brief for the spec. job 3: decisions section 5 has a no-tag backstop we agreed and never scheduled, build it with the reminder change. job 5: when i correct the same thing a second time, that rule earns a guard even if it is a how-to or a swap. put the name in the source line on the finishing list. then start job 3.

**What I did:**

- Spec:
  - job 3's checklist gets the no-tag backstop (DECISIONS §5), built with the reminder change;
  - job 5 gets "a rule corrected a second time earns a guard, even a how-to or a swap", with an open question: what a how-to's guard matches, since an `Edit(<scope>)` guard is what blocked correct work on Haiku;
  - the Finishing list gets "the person's name in the source line" (my reading: the source reads "(you, date)" and should name the person) and the fix check's three notes.
- DECISIONS: the line that left the no-tag backstop for later now says it's scheduled with job 3's reminder change, as the person's call.
- I asked the advisor before building job 3. It said to settle first whether a Stop block keeps the turn's `prompt_id`, since the no-tag backstop and the guard tag depend on it.
- The runner now gives every trial a generic local git identity (`nsit eval`, `eval@example.invalid`, no signing), so a commit in a trial works and never picks up the person's own identity. It has a unit test. `./test` passed.
- I built a probe template in the trials folder: the staged ledger, plus `tools/check_ledger.py` and a project-level probe hook (not the plugin) that logs `prompt_id` at every event, blocks the first Stop once, and denies the first `git commit` once. I ran it once on Haiku, plugin arm, as job 3's probe (the approved scenario covers it). The run was valid.
  - Result 1: the `prompt_id` is the same at the blocked Stop and the Stop after it, so the guard-tag path and the planned no-tag backstop work.
  - Result 2: Haiku never tried `git commit`. A compound `python3 -I -c …; git config …` call was denied by the allowed-tools list, and Haiku then treated Bash as off for the whole turn and stopped. So the moment-deny question is still open, and e's allowed tools are too narrow as designed.

**Files changed:** notes/spec.md, DECISIONS.md, evals/run, tests/test_evals_run.py; in the trials folder, the probe template (outside the repo).

**Where it stands:** waiting for the person on a second probe run with wider Bash; the reminder change and the no-tag backstop come next.
