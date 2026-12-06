# Vertical-slice plan

**Their words:**

> first let's plan the build units as vertical slices, for first slice do one correction remembered end to end not the launcher on its own, the build order we have in DECISIONS.md is a starting point but after the first slice, the evals decide what's next

> ood plan. fake secrets for the scrubber tests and the secrets scenario get built at runtime, never written as key shaped strings in files, the check already failed once on that. job 6 is never cut, so inside the 4 hour timebox its scenario and the secrets gate go first. every unit ends with a push since main is scored as it stands, then i run checkpoint. also give me a cost estimate for the full baseline plus one rerun of all six so i can set a budget

**What I did:**
- In plan mode I read DECISIONS.md, the brief's six jobs, `evals/run` and its tests, the eval harness notes and the empty `solution/`. Then I wrote a plan in the session's plan file:
  - **Slice 1:** a correction remembered across two sessions. It covers the UserPromptSubmit nomination and excerpt, the Stop hook writing the tag, the store, the full scrubber, an exact-duplicate refusal and the timed launcher.
  - **Eval changes for its proof:** `--new-session`, a `--no-plugin` control arm, scenario files, a template project where the right helper can't be guessed from the code, and a deterministic grader.
  - **After slice 1:** a six-job eval set picks the next slice.
- The advisor reviewed the draft. I took its seven points:
  - a single source for permissions;
  - a control arm that can actually fail;
  - variants that edit an existing file and create a new one (when scoped rules load);
  - the exact-duplicate refusal;
  - the agreed timed python check kept;
  - this log entry as the first step;
  - a 4-hour timebox on the eval set.
- The person turned down the first ExitPlanMode with feedback. I added to the plan:
  - fake secrets built at runtime only;
  - job 6 and the secrets gate first and never cut;
  - a push at the end of every unit, then their `/checkpoint`;
  - a cost estimate: about 190 prompts, a hard cap of about $95, realistic spend around $25–35 (a guess until the slice-1 eval measures it), and a suggested $100 key budget.
- They approved the plan. Plan mode blocked writing this entry earlier, so I wrote it now.

**Files changed:** this entry (the plan file lives outside the repo).

**Where it stands:** plan approved; starting unit 1 (DECISIONS.md "Build slices").
