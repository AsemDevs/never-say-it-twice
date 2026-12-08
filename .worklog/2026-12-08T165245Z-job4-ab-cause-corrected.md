# Job 4 a/b fail cause corrected: settle, not the reader

**Their words:** none since the last entry. This entry follows a message from the job 5 session, not from the person.

**What I did:**
- **Job 5 questioned my stated cause** for the job 4 a and b fails. I had said the reader reads the working call as nothing.
- **Wrote a scratch probe** that replays session 1's Bash calls from a run's transcript, with their recorded output, through the clone's lessons code. I ran it on both failed runs at 6f7dbd6.
  - The reader does read the call: `make test PYTHON=python3` comes back as an earlier part, and the runner as worked.
  - `settle` then marks the failed `make test` as settled, because the earlier part reran it. So nothing was paired and no lesson was kept.
- **My earlier report to the person and to job 5 was wrong on this.** I sent job 5 the corrected wording and corrected it with the person.

**Files changed:** this entry. Outside the repo: the probe script.

**Where it stands:** the scope c runs on 6e73aa8 are still going.
