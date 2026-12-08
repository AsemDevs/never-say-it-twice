# Reader widening with shlex: built, replayed on every recorded call, under review

**Their words:** "go reader. and from now: review your units in your own clone with a general agent on the reviewer rules, not the reviewer agent in the main checkout"

**What I did:**
- **Wrote a scratch replay script** that runs every Bash call recorded in all my run folders through the reader. Each test-running call is labelled worked, failed or unsure from its error flag and output. On main's reader:
  - 404 calls in all: 39 worked, 95 failed, 39 unsure, 231 not test runs;
  - 9 worked test runs read as nothing: an earlier part sent to /dev/null, `which X &&` before a piped runner, and a quoted grep pattern before `;`.
- **Built the reader change, tests first,** in a scratch clone of main with the job 4 evals patch applied.
  - A front end splits the call with Python's shlex in non-posix mode, so quotes stay on words. It drops the setup steps the person named, and no value reaches what is kept.
  - What shlex can't split as the shell would reads as nothing. That also fixes a bug on main: a `#` comment was read as a separate command.
- **Fixed my own bugs as the tests found them:**
  - a name clash with an existing helper;
  - a setup flag lost when a `$(…)` value was folded into its word;
  - a quote inside a word splitting wrongly;
  - exit echoes being dropped as looks.
- **Flipped four pinned "reads as nothing" cases** that the person's new calls change:
  - export before the command;
  - early run c2's call;
  - a quoted `;` before an exit-echo pair;
  - `which X && runner | tail`. This narrows the person's earlier "no tail after looks" call for `which` and `type` only.
- **`./test` passed in the clone.**
- **Replay with the new reader:** 0 violations, and exactly the 9 calls changed. Three `ls … 2>&1; runner` calls still read as nothing: reading them would make a piped run read as failed.
- **Updated DECISIONS and the README.**
- **Started a general agent** to review the unit in my clone on the reviewer rules, as the person asked. A local base commit in the clone was denied, so the review prompt names which parts of the diff are the already-reviewed evals patch.

**Files changed:** this entry. Outside the repo: the scratch clone; replay scripts and outputs in my scratch folder.

**Where it stands:** waiting for the review agent's report.
