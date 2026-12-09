**Their words:** readme result line: make it one short line. every final test passes with the plugin, without it claude repeats the mistake, details and exceptions linked to evals/README.md. make sure that page has the two early job 3 sets

**What I did:** The light review of README tidy r10 passed: the diff matches the patch, the test files change comments only, the guardrails hold, and the video link and stop-hook line are present. Then I made two README edits on the person's calls. Line 25: the example now says "(an example of what it keeps; "nsit eval" stands for your git user name)", with no eval-run claim. Line 9: the result line is now one short line linking evals/README.md#results. I checked that evals/README.md has the two early job 3 control sets (rows 192-193). `./test` passed and `./check` has no FAIL. Requirements r4 still applies cleanly on top. The rerun results patch no longer applies, because it rewrites the same headline, and its 21-of-23 result doesn't fit "every final test passes". I told cleanup to hold its rebuild and am asking the person. A fresh light `reviewer` is checking the tidy plus my two edits.

**Files changed:** staged: README tidy r10 plus README.md lines 9 and 25.

**Where it stands:** not finished: waiting for the light review, and the person's call on how the rerun result fits the new line.
