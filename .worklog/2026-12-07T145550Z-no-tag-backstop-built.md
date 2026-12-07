**Their words:**

> yes probe 2, yes c reruns. also one haiku run of a plain task that trips the word list, to check the backstop doesn't make it keep junk.

**What I did:**

- Probe 2 (Haiku, the same probe template with `Bash(python3 *)` allowed): the run was valid, but Haiku's first multi-line `python3 -I -c …` test call was denied anyway. It then said "Bash is still denied" and never tried to commit. That's the second failed round on the probe setup, so I stopped there to report it; the moment-deny question is still open.
- I built the reminder change and the no-tag backstop:
  - the reminder now leans to keeping when unsure, and says a plain request gets no tag;
  - the prompt note records `nominated`;
  - Stop blocks once when this turn was nominated and the reply kept no tag. The ask repeats the tag's form, adds the guard ask when the words forbid, names a refused tag's reason, and offers "nothing to keep" in one line.
- Tests: the backstop (asks once, never with `stop_hook_active`, not for another turn or an unnominated one, the guard ask when the words forbid, a refused tag's reason). Five older tests that expected silence now expect the ask. There's a new test that pins which scenario prompts the word list nominates: all corrections, plus two plain tasks (job 6 a's session 2, "…not JSON", and job 1 new-file f's session 2). `./test` passed.
- DECISIONS §5 records the build: the person's calls, my details, and the probe's finding that a Stop block keeps the turn's `prompt_id`. It also records landing this as its own unit (mine).
- I started the approved Haiku runs in the background: job 1 c three times, and job 6 a once as the plain-task check.

**Files changed:** the plugin's nominate and main modules; the hooks and nominate tests; a new scenario-nomination test; DECISIONS.md.

**Where it stands:** not finished: waiting on the four Haiku runs; then the reviewer, commit and push. The moment-deny probe needs the person's call.
