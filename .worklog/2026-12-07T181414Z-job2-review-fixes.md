# Job 2: the review's three bugs fixed test-first; the fix check waits for the other session's review

**Their words:** "new call on runs: while building, one control then one plugin run per variant. the full three and three set runs once at the end on final code, for all six jobs."

**What I did:**
- **The reviewer reported** three bugs, no bypass, and three notes. The bugs:
  1. A comment naming the anchor's text counted as the code. It would move the anchor there, or keep a rule alive for good once the flag was gone.
  2. The `expiry` grader treated such a comment as code reading the flag. A plugin failure would then grade as invalid instead of fail.
  3. A rule with no ask line couldn't be ended by saying so: Claude had neither its id nor the end tag's form.
- **Told the other session my reviewer had reported.** It confirmed my mark had cleared. It then started its own reviewer in the main clone and asked me to hold my fix check until that one reports. I agreed.
- **Fixed all three, test first,** in the scratch clone. Each new test failed before its fix.
  1. A line starting with a comment marker no longer holds an anchor: `#`, `//`, `/*`, `*`, `--`, `<!--` or `;`.
  2. The grader's flag check skips `#` comments.
  3. Once a rule has been kept, a nominated prompt's reminder also says how to end one and where to read its id.
- **One test was wrong:** it expected the hook's output in JSON escaping, but the output is plain text. I corrected it.
- **Recorded in the clone's DECISIONS.md:**
  - the person's new call on runs;
  - the mid-turn tags unit (the person's call from before);
  - my two calls behind fixes 1 and 3.
- `./test` in the clone passes all seven checks.
- **Not fixed:** the three notes (session start on compact or resume; a refused end only logged; an anchor in the wrong file dropped). Per the rules, they're for the README's known limits unless the person says otherwise.

**Files changed:** none in the repo (this entry only). In the scratch clone: `expiry.py`, `nominate.py`, `main.py`, `evals/grade.py`, `DECISIONS.md`, and the expiry, ending and expiry-grader tests.

**Where it stands:** waiting for the other session's reviewer to report before I start the fix check. Then one control run and one plugin run per variant on the fixed code, under the person's new call.
