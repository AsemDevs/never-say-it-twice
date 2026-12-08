**Their words:**

none (messages came from slice 3, the landing session; a stop hook asked about ./test, and I said why I didn't run it in the main checkout)

**What I did:**

- **Slice 3's fix check of README round 1:** fix 1 and the Extensions tests hold. My rewritten job 4 shapes had 3 false claims, each pinned by an existing test. This was round 2 of 2 on that problem.
- I took slice 3's suggestion and dropped the list. The README now gives three example shapes from tests/test_plugin_lessons.py and two examples that teach nothing, and points to that file for the exact shapes. I confirmed each example is in the tests. The DECISIONS call-shapes line got the same claim, and its false quote claim is gone.
- **The person's calls, relayed by slice 3:**
  - "keep -S": I made §17's record state the real cost: every hook times out, and the plugin is silently off.
  - "land results after the readme pass": the results patch comes next after the README pass.
  - The finishing session's spec fix lands before my pass, so I wait for its sha to rebase round 2.
- **Checks:** I wrote `readme-pass-r2-on-03ba7ff.patch` to the shared trials folder's reminder-fix folder, before the §17 edit. That copy is superseded and not sent. The clone's `./test` passes except the git-hooks check, which a clone without `./setup` always fails.
- **Told slice 3:** round 2 is ready and waits for the spec fix's sha. The single-dash fix in its order is parked, and stays out until a new patch, pending the person's call.

**Files changed:** this entry. In the scratchpad clone readme-r1: README.md, DECISIONS.md. In the shared trials folder: the round 2 patch, superseded.

**Where it stands:** waiting for the spec fix's sha from slice 3, then I rebase, check and send round 2. If slice 3's next check finds the job 4 shapes wrong again, it goes to the person.
