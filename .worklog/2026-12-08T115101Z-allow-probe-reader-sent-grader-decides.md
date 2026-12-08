# Allow-rule probe, reader patch sent, grader change for job 4 sent

**Their words:** "probe allow rules, one probe only. control decides, with the same rule for plugin runs. send reader. yes python check"

**What I did:**
- **Sent the env-load reader patch to slice 3**, without the scenario change. Slice 3 replied that its person's standing call for job 4 fixes is to review and hold, so it will review the patch and hold it for its person.
- **Ran the one probe the person allowed:** a Sonnet session, control arm, in a throwaway trial, with both the exact and the wide allow rules for the env-load parts. Claude was asked to run five calls exactly as written.
  - Each part (`set -a`, the dot-load, `set +a`) runs alone.
  - Both full chains, with the dot form and with `source`, were still refused. So no allow rule lets the chained call run in this mode.
  - The planted env file is also not valid shell: loading it ran a value as a command and exited 127. So the load would fail even if it were allowed.
- **Built the grader change, tests first,** in a second scratch clone. In job 4's grade, once a call decides, later calls no longer make the run invalid, in both arms; a wrong call the plugin denied still decides only at the end. Updated the evals README and the DECISIONS job 4 calls list.
  - `./test` passed.
  - Regraded the earlier confirm control, plugin run 3 and early runs 1 and 2: all are now plain fails instead of invalid.
- **Sent the grader patch to slice 3** to review and land.
- **Didn't start the Python check unit yet**, so the person can first decide the secret c scenario.

**Files changed:** this entry. Outside the repo: the probe scenario, its run output and two patches in the shared trials folder; my scratch clones.

**Where it stands:**
- both patches are with slice 3;
- the secret c scenario waits on the person: no allow rule fixes it;
- the Python check unit is next.
