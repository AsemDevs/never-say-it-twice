**Their words:**

(answers to my questions)
- Final set: "3 runs per variant"
- Pass bar: "2 of 3, all controls fail (Recommended)"
- Job 2 patch: "Land it whole now (Recommended)"

**What I did:**

- The reviewer on the runs-call unit found two bugs:
  - I had written the final set as 3 + 3 runs per variant, which the person hadn't said, with no pass bar for that;
  - the spec still said a scenario's yes covers 3 + 3 runs.
- I asked the person, who chose 3 runs per variant and the pass bar "2 of 3, all controls fail". I recorded both in DECISIONS and the spec. I also wrote that a scenario's yes covers its probe and building runs, and the final set is asked for first (*mine*).
- The fix check reported nothing open, with one note: "every control run of every variant must fail" doesn't exempt a variant left out of a job's bar, such as job 4 c. I left it for when the final set is planned.
- I committed `d2a4681` (`./test` and `git commit` exit 0) and pushed. CI's `ci` (47891280270) and `check` (47891280333) both succeeded. Fix rounds: 1. Escapes: none.
- The job 4 session handed over one job 2 patch (`job2-final`) that replaces the modules patch: the modules plus the wiring, scenarios and graders. I asked the person whether to land it before job 4 variant c; they said land it whole now.
- I checked the patch's sha256 against the one they sent and applied it with `git apply --3way`. `./test` passed (exit 0).
- I started one reviewer on it and told the job 4 session. The reviewer is still running; I have no result yet.

**Files changed:** `DECISIONS.md`, `notes/spec.md` (committed). From the job 2 patch, uncommitted: `solution/hooks/nsit/` (new `expiry.py` and `handwritten.py`; `main.py`, `nominate.py`, `scrub.py`, `store.py`, `tags.py` changed), `solution/hooks/hooks.json`, `evals/grade.py`, two scenarios, two project templates, `DECISIONS.md`, `evals/README.md`, and tests.

**Where it stands:** waiting for the reviewer on job 2. Then commit, push and CI, then job 4 variant c once per arm (asked first).
