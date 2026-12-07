# Final set: Haiku runs running; run folders sent to the job 5 session

**Their words:** none since the last entry.

**What I did:**
- **Found why every Haiku run comes back invalid:** the grader always marks a smoke run "a smoke run: a harness check, never scored". So the Haiku table will read each run's own checks instead of its verdict.
- **Swapped the monitor** for one that only reports the end of the run or a runner or grader failure.
- **Wrote a report script in scratch** that builds the Sonnet table and the Haiku table.
- **The job 5 session asked for the final set's run folders and run command,** saying the person wants it to fix two job 2 reminders. I sent:
  - the run ids for job 2 a and b, job 3 scope a to d, and job 1 correction a to c;
  - the causes found for job 2 a and b;
  - the exact runner and grader commands.
  - I also told it that eval reruns need the person's own ask, and that the final-set approval doesn't cover its reruns.

**Files changed:** this entry. In scratch, the report script.

**Where it stands:** the Haiku runs are still running.
