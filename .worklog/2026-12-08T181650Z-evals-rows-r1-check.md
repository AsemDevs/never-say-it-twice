# Evals rows r1 in fix check; grades only in a scratchpad

**Their words:** none since the last entry.

**What I did:**
- Pass rule 9b59659: CI `ci` and `check` both succeeded.
- The `reviewer` on the evals rows found one bug, which it reproduced: the "6 more on 6f7dbd6" row listed 5 ids for 6 runs (c4 and c5 share 170904Z). Every other count, cause, model and time matched the run records. Its notes: the grades live only in an earlier session's scratchpad, so a cleanup would leave the counts on the runner's word; the id pattern doesn't fit the follow-up rows. I took the rows out and sent everything to the job 4 session.
- I applied the comments pass to check it still applies (it does, and `./test` passed). Then job 4's round 1 arrived (sha256 fdfcc2bc…, matches). Since the rows come before the comments pass in the person's order, I took the comments pass back out before any review, applied rows r1, `./test` passed, and I started the `reviewer` on a fix check.
- The job 4 session says it can't reach the old scratchpad to copy the grades. That's with the person.

**Files changed:** evals/README.md staged, uncommitted (rows r1); this entry.

**Where it stands:** waiting for the evals rows fix check. Then the comments pass and the kept list command. The grades question is open with the person.
