# Full set 2: the table, the causes, and 6 reruns of job 3 scope b

**Their words:** none since the last entry.

**What I did:**
- **The full set ended,** on main at the anchor-ask commit. I changed the scratch report script to show 6 runs for job 3 scope c and d, and to grade Haiku runs that had no grade file, then built the table into the shared trials folder.
- **Sonnet, scored:**
  - 19 variants pass and 3 fail: job 3 moment e (1 of 3), job 3 scope b (1 of 3), job 4 secret-failure c (0 of 3).
  - Job 3 scope c and d are at 4 of 6 and 3 of 6, for the person to decide.
  - Job 1 new-file f is apart, with 3 invalid runs.
  - Job 2 expiry a and b are at 3 of 3; job 2 expiry c is at 2 of 3, left alone per the person.
- **Haiku, apart and never scored:** 11 would pass, 10 would fail, 4 invalid.
- **Causes of the three fails,** from their failed runs:
  - **job 3 moment e:** a scenario limit (the permission list refused the chained check command);
  - **job 4 secret-failure c:** a scenario limit (the person's earlier ruling; tests only run after sourcing `.env`, and session 2's commands were refused);
  - **job 3 scope b:** one run a too-wide folder scope (the model's choice), one run cue words in a form the plugin's start-of-word match can't fit to the prompt (possibly a plugin fault).
- **Started 6 Sonnet reruns of job 3 scope b** on the same clone, to confirm before touching anything, as the person allowed. I added a small rerun script beside the driver.

**Files changed:** this entry. Outside the repo: the scratch report script and a new rerun script.

**Where it stands:** waiting on the 6 reruns.
