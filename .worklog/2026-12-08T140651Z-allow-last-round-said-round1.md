**Their words:**

yes allow trailing star only. last round on allow: if its check finds anything, send the shell check without allow

**What I did:**

- **Shell check.** `allow` now keeps a pattern only when it holds one `*`, at its end, and the prompt names the words before it. Tests cover four bad patterns and one good one. DECISIONS records the person's call, plus a listed limit: a guard wider than a linked folder further down. Clone ./test passes except the clone's git-hooks check.
- **Said line.** Its review (a general-purpose agent) found two bugs: `privateKeyPem`-style names, and pass/pw joined without `_` (`DBPASS=hunter2`, `userPW`), were still quoted.
  - Fix round 1: key counts anywhere, and pass/pw/pwd count when joined to a name; "tests pass", "it passed" and "run pwd" stay quoted.
  - Updated DECISIONS §6. Clone ./test passes except the clone's git-hooks check.
- Started two general-purpose fix checks in parallel: the allow round (the last, per the person) and the said-line round 1.

**Files changed:** this entry only in this checkout. In the clones: main.py, scrub.py, DECISIONS.md and tests.

**Where it stands:** waiting for both fix checks.
- If the allow check finds anything, the shell check is sent without allow, as the person said.
- Both units then go to slice 3 for landing, rebased onto main.
