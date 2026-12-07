**Their words:**

(none since the last entry; this follows the first reviewer's report on the spec commit)

**What I did:**

- The first reviewer of the spec commit reported one bug and seven nits, and didn't run its verdict.
  - **The bug:** the Finishing checklist said "the three proposed CLAUDE.md lines". The committed handoff lists four: the job 6 session added a line about tests not depending on the person's machine.
  - **The nits, recorded, not fixed:**
    - "applied here, in review" describes the scrubber fixes, which are stashed in this commit's tree;
    - "jobs 4 and 5 meet proposal 3", but job 4's competing instruction is in its README, not a `CLAUDE.md`;
    - the demo run "replaces job 1 once through tmux" while DECISIONS still records that call;
    - job 4's Files list names one scenario file and one template, not three of each;
    - whether "yes job 4 scenario" covers variant d's runs;
    - "Bash is denied" is credited to job 1 as a whole, and job 4 c's secret comes from the `.env`, not a paste;
    - job 3 cites §1 and §7 where the jobs table gives §1 and §2.
  - It also ran `./check`, whose FAILs and WARNs are the known ones.
- I fixed the bug: the line now says "the four proposed CLAUDE.md lines in `notes/handoff.md`". I restaged, and `./test` passed.
- I started a fresh reviewer to check only that fix. It is running, and I have no result yet.

**Files changed:** `notes/spec.md` (one line, staged), this entry.

**Where it stands:** waiting for the fix check. If nothing is open: commit the spec, then the scrubber unit.
