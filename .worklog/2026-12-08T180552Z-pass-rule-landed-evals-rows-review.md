# Pass rule landed; evals rows in review

**Their words:** "land evals rows"

**What I did:**
- Keytool fix 15ea12f: CI `ci` and `check` both succeeded.
- The `reviewer` on the pass-rule line reported nothing open and recorded its verdict. It checked the first-3 outcomes for scope c (r1 and r2 kept a rule, r3 didn't) and scope d (all kept) against the trial folders. Three notes: the other rows' first-3 outcomes rest on the runner's word; "more runs to look into a drop" covers scope d's runs, which were planned beforehand; DECISIONS words the bar without "first" or "valid". I committed `9b59659` (`./test` passed in the hook, `git commit` exit 0) and pushed it.
- On the person's "land evals rows", I applied the rows (sha256 1a89f353…) on 9b59659, `./test` passed, and I started the `reviewer`, asking it to spot-check run ids against the trial folders.

**Files changed:** in 9b59659: README.md, work-log entries. Uncommitted: evals/README.md (evals rows, staged); this entry.

**Where it stands:** pass rule pushed; I haven't checked its CI yet. Unit report: `./test` 0, `git commit` 0, reviewer: nothing open, fix rounds: 0, escapes: none. I'm waiting for the evals-rows review. Then the comments pass and the kept list command.
