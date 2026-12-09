**Their words:**
fix scope c and job 4 a. find why from the failed runs first, smallest fix that addresses the cause, not the test. then rerun only those two variants, 3 runs each, and send the patch to slice 3 after the env prefix fix. if job 4 a's fix touches the lessons code, coordinate with job 4 so you don't both edit it. if it isn't passing by the time the rest has landed, tell me and we report as is

**What I did:**
- In the meantime I had:
  - written a per-variant comparison against 6f7dbd6 into evals/results (git-ignored);
  - told slice 3 that my later patches don't touch the README example line.
- Slice 3 then wrote:
  - The person's order is the tidy with the example fix, requirements r4, my rerun results, then job 4's env prefix fix.
  - The person rewrote the README result line to "every final test passes with the plugin; without it, Claude repeats the mistake", with a link to evals/README.md Results.
  - My rerun-results-r1 no longer applies, and its 21-of-23 result doesn't fit that line. Slice 3 is asking the person how the rerun should sit, and asked me to hold the rebuild until they answer.
- For this ask:
  - Messaged the job 4 session that I won't edit the lessons code until we agree who does.
  - Started two read-only diagnosis agents, one on job 3 scope c's failed runs (r1, r2, r8) and one on job 4 failure a's (r1, r3), each comparing with passing runs and naming the code path and the smallest fix. Neither result is in yet.

**Files changed:** none here except this entry.

**Where it stands:**
- Diagnosis running.
- The rerun-results rebuild is on hold for the person's answer through slice 3.
