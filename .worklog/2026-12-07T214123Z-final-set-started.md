# Final set started

**Their words:**
> run the final set from a fresh clone of main: 3 plugin runs per variant for all six jobs on sonnet, no control runs. a variant passes with 2 of 3. report one table, and tell me at once if a variant fails 2 of 3

**What I did:**
- **Cloned main fresh from GitHub** into a scratch folder, at `0bc5458`.
- **Read how the final set is defined** in the eval docs and DECISIONS. DECISIONS keeps the person's earlier call that one Haiku plugin run per variant goes with the final set, as a smoke check reported apart.
- **Wrote a driver script in scratch.** It:
  - reads every variant from the clone's 12 scenario files;
  - runs each variant's 3 `claude-sonnet-5-5` plugin runs side by side, with unique run ids;
  - grades each run with the clone's grader;
  - prints an alert as soon as a variant has 2 runs that didn't pass;
  - then queues one Haiku smoke run per variant.
- **Dry-ran one variant** to check the flags.
- **Started the driver in the background,** with a monitor on its variant and alert lines.

**Files changed:** this entry. In scratch, the driver. In the shared trials folder, the final-set log folder.

**Where it stands:** running.
