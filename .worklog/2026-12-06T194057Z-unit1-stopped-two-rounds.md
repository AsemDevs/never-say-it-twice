# Unit 1 stopped: two review rounds on the same grader problem

**Their words:**

(none since the last entry)

**What I did:**

- Reviewer round 2 confirmed four of round 1's fixes:
  - the README denials row;
  - every rule copy counted;
  - only the plugin's own folders skipped;
  - a Read of the rule file counts.
- It reported four bugs that are still open:
  1. a fenced block counts by its first line, so a `# comment` or a `cd` line is taken as the command;
  2. the first command-like span wins, so the order of the reply decides the verdict, in both directions;
  3. a package run written as `cd packages/cli && npm test`, or "in `packages/cli`, run `npm test`", still counts as the root run;
  4. Grep is allowed in session 2, but a Grep that shows the rule file doesn't count as the rule being in context. Whether Claude Code's Grep searches `.claude/` is unchecked.
- Bugs 1 to 3 are the same problem round 1 raised: deciding from free text which command a reply recommends. CLAUDE.md says two failed rounds on the same problem means stop and report, so I stopped. I made no further edits after the report.
- The reviewer also recorded these nits:
  - my regrade still used the old `wrong` pattern, because the grader reads it from each run's saved summary. So DECISIONS' "regraded the same" claims more than was checked; a bare `npm test` gives the same result either way;
  - `session_touches` and the rules folder are each read twice;
  - a module-level `assert` in the test.
- **Correction to an earlier entry:** the 191501Z entry says "all are valid, nothing was denied". That's wrong. Each run had two Bash calls denied in session 1, Claude trying to run `npm test` and then the `quick-check` command itself. No Edit or Write was denied.
- I reported the problem to the person with three options and a recommendation.

**Files changed:** this entry.

**Where it stands:** blocked, waiting for the person's call on how variant e's grader should decide what the reply recommends. Unit 1 is uncommitted; `./test` passed on the current tree. Fix rounds: 2.
