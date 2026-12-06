# Recall fix: plan approved

**Their words:**

> read notes/handoff.md and plan from its next step. done means e fails first, passes after the fix, and a, b and c still pass. one thing it doesn't cover: that rerun runs the secrets gate live for the first time, and DECISIONS expects c to fail it. if it does, that's the next unit, before any new job. from here it's only the plugin and its evals, no new dev tooling. the scorer never sees it.

**What I did:**

- I read the handoff, DECISIONS, the eval README, the job 1 scenario, the runner, the grader and the plugin's store, reminder, tags and hook entry point. I checked one saved run to find where the final reply text sits (the `result` field of the result event).
- I asked the advisor for a review before writing the plan. It flagged the order of work (run e before any plugin edit), a separate template and grader for e, a precise definition of "fails for this reason", no PATH lookup in the fix, and listing every run for approval. I took those on.
- I wrote the plan in plan mode, and the person approved it. Unit 1: job 1 variant e (its own scenario file, a new `cli-workspace` template whose `CLAUDE.md` names a competing command, and a `command` grader), run once as a Haiku smoke run and three times on the unchanged plugin. Unit 2: the store files command rules in `project.md` whatever the tag's scope, the reminder asks for that, regression tests, then e three times and a, b and c once each. The approval covers those runs.
- Plan mode blocked this entry during the planning turn, so I'm writing it now, before any building.

**Files changed:** none yet (the plan file is outside the repo).

**Where it stands:** not finished. Next: `./test`, then build unit 1.
