**Their words:**

> read notes/handoff.md. first one measurement: the plugin has to work on a smaller model too. run job 1 and job 6, a to c, on haiku and tell me what fails before you start job 3. no fixes yet.

**What I did:**

- I read the handoff and the eval notes on running and on the Haiku (`--smoke`) mode.
- I dry-ran job 1 variant a with `--smoke` to check the command line, then started the six runs in the background, one after another, plugin arm: job 1 (correction) a, b, c and job 6 (guard) a, b, c, all on `claude-haiku-5-5`. These are the separate Haiku measurement, tagged smoke, and never count toward the scores.
- No code changed, as asked.

**Files changed:** none.

**Where it stands:** not finished: the six runs are going; grading and the report on what fails come when they end.
