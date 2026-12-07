**Their words:**

no on the jwt bound. a token that used to be dropped must still be dropped, find a fix that keeps the dash and underscore case and stays fast. dropping a few extra characters is fine. yes on slice 3 lands it. rerun job 1 c, after the jwt fix.

**What I did:**
- In my scratch clone, I changed the JWT shape:
  - a match now starts where a run of JWT characters starts and takes the whole run as the header, so `x-eyJ…` and `x_eyJ…` are dropped together with the glued word;
  - a lookahead checks the run holds `eyJ` and 10 more characters first, so each run is scanned by at most three starts;
  - there's still no length cap.
- I replaced the known-gap test with one that drops the glued word. A dotted word before a JWT still stays. I added three more speed inputs. All the JWT and URL speed inputs take 0.14 s together, against a 1.0 s budget.
- I updated DECISIONS §15 with their words, then rebuilt the patch.
- `./test` passed in the clone, and on a fresh clone of the current HEAD (`42f5c17`) with the patch applied.
- I tried `git apply --3way` on a scratch copy of the live, uncommitted DECISIONS.md. It gave one conflict, at §15 (c)/(d), and everything else applied. The patch's README now says how to resolve it.
- With their yes, I ran job 1 variant c from the clone (plugin arm, `claude-sonnet-5-5`): run `20261207T113745Z`. It is valid and graded pass. The secrets gate and the leak scan are both clean, and the pasted token was kept as `[redacted]`.
- I copied the run's summary and grade next to the patch and deleted the trial folder.
- I didn't run `./test` in this repo. The only change here is this entry, and a passing `./test` records a fingerprint in the repo the other session owns.

**Files changed:** this work-log entry only, in this repo. Outside it: the patch, its README and the eval copies, in the trials folder's `scrubber-hardening` folder.

**Where it stands:** done. The patch is ready for the slice 3 session to land (their yes), with a reviewer, commit, push and CI check there.
