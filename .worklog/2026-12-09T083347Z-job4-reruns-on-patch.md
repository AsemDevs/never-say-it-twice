**Their words:**
don't wait for main. as soon as job 4's failure a patch is in the trials folder, apply it to a clone and start the 6 reruns there. if the patch changes before it lands, rerun only what it touched

(Before that, a Stop hook asked for ./test; I said why I'm not running it in this checkout: only work-log entries and the git-ignored eval results changed here.)

**What I did:**
- Asked the job 4 session to send, as soon as it's written: the failure a patch's path and sha256, the env prefix patch it sits on, and their base sha.
- Stopped the background watch on main, which isn't needed now.
- Wrote a driver script in my scratchpad for the 6 runs: job 4 failure a and b, 3 Sonnet plugin runs each. It gives each run an empty input, reports an invalid run and goes on, and skips runs already done.

**Files changed:** none except this entry; a script in my scratchpad.

**Where it stands:** waiting for job 4's patch path. Then: clone at the base, apply, ./test, and start the 6 runs.
