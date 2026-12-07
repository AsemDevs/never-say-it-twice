# Job 5 as a patch: the plan and the three scenarios, shown before building

**Their words:** "build job 5 from the spec as a patch, the way job 4 was built: clone main in your scratch folder, apply the job 2 modules patch from the trials folder first, never write in this checkout. the session slice 3 is the only writer and lands it. show me your plan and each eval scenario in a few lines before you build."

**What I did:**
- Read the handoff, the spec's job 2, 4 and 5 sections, DECISIONS §1 to §16, the job 2 modules patch README, the job 4 patch README, and the staged job 5 scenario and template in the trials folder.
- Checked what the plugin already has: an exact-text duplicate check only. There is no `replace` tag, no caps, no overlap dedupe and no proposals yet.
- Traced the staged scenario turn by turn and found four problems:
  - variant c never reaches a `replace` if an accepted proposal retires the plugin's rule;
  - variant b's restatement and its second-correction guard have no live rule to attach to;
  - the control can edit `CLAUDE.md` itself, because Edit isn't limited to `shop/`;
  - session 2 can copy the logging style from session 1's code.
- A helper agent (the advisor) reviewed my reading and agreed on all four.
- Wrote the plan and the scenarios with fixes for the person. I built nothing and wrote nothing outside this entry.

**Files changed:** this entry only.

**Where it stands:** waiting for the person: approval of the plan, of the scenario changes, of the design change for accepted proposals, and of the how-to guard's form.
