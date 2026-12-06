**Their words:**

(none since the last entry: this reply was started by the reviewer's report on the Bash deny)

**What I did:**

- The reviewer told me it found nothing open on the Bash-deny change, that `./test` passed, and that it recorded its verdict. Five nits, recorded, not fixed:
  1. the name `names` holds a yes/no, not names;
  2. the deny list accepts names the comma join would split, doesn't catch a tool in both lists, and `allowed_tools` still isn't checked;
  3. no end-to-end test that a scenario's deny list reaches each turn;
  4. the results row shortens the Bash command without marking the cut, and leaves out the clean leak scan;
  5. the harness "Limits" line in DECISIONS lists only allowed tools.
- Added the approved line to CLAUDE.md's Evals bullet.
- Trimmed variant f's text in DECISIONS to the person's calls, their reasons and a pointer to `evals/README.md`. The "Variant f, as built" section became "Variant f, the calls", and the Unknowns row's pointer was updated. Before cutting, I checked that each grader detail was already in the README. Older sections were left for Finishing, as the person said.
- `./test` passed. Started the reviewer on the docs changes; it is still running.

**Files changed:** CLAUDE.md, DECISIONS.md, plus the reviewed runner, scenario, test and README changes (all uncommitted).

**Where it stands:** not finished: waiting for the reviewer, then commit, push (which prompts), and stop for the person's checkpoint.
