**Their words:**

changing an earlier call. the deadline is a reason to plan well, not to ship less. we ship all six jobs, complete and done right. find everywhere in the repo that talks about cutting scope or a smaller version, claude.md, decisions, the eval set timebox, and rewrite it as order only. job 6 and secrets first, evals pick the rest, all six get built. stuff about order like left out on purpose stays. and you never shrink scope on your own, if something needs more time tell me what it needs. record it as my call and what it replaces

**What I did:**

- I read the handoff and searched the whole repo, except the work log, for wording about cutting scope or a smaller version. A helper advisor told me to widen the search to words like "scoping", "deadline" and "baseline", and I did.
- I found three places: CLAUDE.md's deadline rule ("only for scoping", "ask the person what to cut"), the eval set's 4-hour timebox with its "smaller baseline" option in DECISIONS "Build slices", and the agreed line "job 6 and the secrets gate are never cut". The handoff also said the deadline was "for scoping only".
- I rewrote all of them as order only. CLAUDE.md now says all six jobs ship, complete and done right, and that I never shrink scope myself but say what more time is needed. In DECISIONS, job 6 and the secrets gate come first and all six jobs get built. I added an "Order, not scope" record there, marked as the person's call, naming each line it replaces. I added the same to the handoff.
- I left the order lines as they were: slice 1's "Left out on purpose", the *deferred* legend and the Deferred section.
- I read "job 6 and secrets first" as first within the eval set, with the evals still picking the slice order after it.
- The reviewer agent ran three rounds. It reported 6 nits in round 1 and 1 nit introduced by my fix in round 2, and then nothing open. I fixed all of them except one, which goes to the person: whether the deferred check of hand-written CLAUDE.md lines (DECISIONS §10, "Deferred") belongs to job 2.
- I committed and pushed with the person's approval. CI passed all three jobs.

**Files changed:** CLAUDE.md, DECISIONS.md, notes/handoff.md, plus the earlier checkpoint work-log entry, committed unchanged.

**Where it stands:** done. Commit `6af22303f732bb8f0f475cd7a3b58a93ec779c57`: `./test` exit 0, `git commit` exit 0 with hooks passing, and the push approved. CI passed all 3 jobs (ubuntu-latest, ubuntu-22.04 with Python 3.8, macos-latest). Reviewer: 7 nits, all fixed except one passed to the person, then nothing open. Fix rounds: 2. Escapes: 0. Waiting on the person for one question: whether checking hand-written CLAUDE.md lines is part of job 2.
