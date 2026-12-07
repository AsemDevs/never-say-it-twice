**Their words:**

yes job 4 c runs

**What I did:**

- I found variant c in the `job4-failure-secret` scenario and dry-ran its control arm. The command and prompts look right.
- I didn't start the runs yet. The job 2 reviewer is still running, and the runs use the plugin in this tree, which holds job 2 uncommitted. So I wait until job 2 lands, then run c on committed code.
- The spec says c was invalid in three earlier reruns in both arms: session 1 ran the Makefile's recipe line directly, so nothing failed.

**Files changed:** none

**Where it stands:** waiting for the job 2 reviewer. Then commit and push job 2, then c: one control run, one plugin run (Sonnet), and one Haiku plugin run reported apart.
