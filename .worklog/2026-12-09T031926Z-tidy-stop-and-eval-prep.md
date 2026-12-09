**Their words:**
prepare the final eval rerun now: same scored set as 6f7dbd6, sonnet, keep the cost fields in the export. dry check the runner in a clone of 44763fe, then start the real run on main the moment job 4's fix lands, and report pass counts per variant against 6f7dbd6. i approve the paid runs for this

**What I did:**
- README tidy r4: the fix-check agent found the guards limit still overclaims. The check after a shell call lists files and links only, so an empty folder made or removed by a command the check before the call can't read is never told (`sh -c 'mkdir …'`, a relative path after `cd`, other letter case on a Mac).
  - This is the second failed round on the same line, after slice 3's landing review, so I stopped under the two-rounds rule.
  - I told slice 3 not to land r3 or r4, and I'm reporting a proposed wording to the person.
  - The check's other answers held: the digest claim, the background and `install -d` facts, the escape check, and the length.
- Eval rerun prep:
  - Made a clone of 44763fe in my scratchpad and wrote a driver script there, finalset.sh. It runs the 6f7dbd6 scored set: Sonnet, plugin arm, 3 runs per scored variant (21 variants), with job 3 scope c 12 and d 6, so 81 runs.
  - Dry-ran all 81 against the clone with the runner's --dry-run. Each printed its turn commands (claude-sonnet-5-5, dontAsk, the scenario's tool list), and none created a trial folder.
  - Asked the job 4 session to send me the main sha once its fix lands, since the real run starts then.
  - I have not changed the export for cost fields: committing cost fields goes against the repo rule that keeps costs out of the public repo, so I'm asking the person how they want it kept.

**Files changed:** none here except this entry; a driver script in my scratchpad.

**Where it stands:**
- The README tidy is stopped and waiting for the person's call.
- The eval rerun is dry-checked and waits for job 4's fix to land. The cost-field question is open.
