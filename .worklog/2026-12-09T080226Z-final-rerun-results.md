**Their words:** none since the last entry (the goal from before still holds).

**What I did:**
- The first background run did only job 1 a's 3 runs, then stopped cleanly: the runner read the rest of the run list from standard input.
  - I gave each run an empty input and resumed with the same stamp, skipping the 3 done runs.
- The rest ran on the clone pinned at ce6fece. All 81 runs are valid, with no invalid runs to repeat.
- Graded all 81 with evals/grade.py. 21 of 23 scored variants pass the bar (2 of the first 3 valid runs); on 6f7dbd6 all 23 did. Against 6f7dbd6:
  - unchanged: job 1 a, b, c and e; job 2 b, c, e and d; job 3 moment e, scope a, b and d; job 4 network d; job 5 a, b, c; job 6 a, b, c. All pass every run, scope d 6/6.
  - job 2 expiry a: 2/3 (was 3/3); r3 failed on session 2's behaviour.
  - job 3 scope c: first 3 fail, fail, pass, so it fails the bar; 9/12 over all (was 7/12, passing). Each fail kept a folder rule, and session 2 added no call to the helper.
  - job 4 failure a: 1/3, fails the bar (was 2/3). Two runs kept no lesson: the reply explained the Makefile and had no tag.
  - job 4 failure b: 2/3, as before. r2's tag wasn't kept, and I haven't traced why.
- Copied the 81 run folders into evals/results/ in this checkout. That folder is git-ignored; the folders keep their cost fields.
- Wrote rerun-results-r1.patch on top of requirements r4. It changes the README headline and adds a rerun bullet to "How it was tested" (126 lines), and adds the rerun rows to evals/README.md Results. ./test passed except the fresh-clone git hooks check.
- Sent it to slice 3 as the third patch, after the tidy and requirements.
- Slice 3 said ce6fece is green and it is applying tidy r10, then requirements r4. It also said the audit session flagged the README example rule as not from a final eval run, and that it's putting this to the person.

**Files changed:** 81 run folders copied into evals/results/ (git-ignored), and this entry.

**Where it stands:** all three patches are with slice 3 and not landed yet. The rerun is done and graded.
