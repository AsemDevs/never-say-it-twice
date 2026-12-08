**Their words:**

yes pre-check round 2. yes reviewer line checkout

**What I did:**

- Batch 4 isn't pushed yet; main is `ec7ca03` (batch 3). I built round 2 in a fresh clone (`pc2`): ec7ca03, then the refactor as a local commit, then round 1's feature applied three-way. The README's limits line conflicted with batch 3's new lines; I kept both. shellwrite.py matched the reviewed version byte for byte.
- Tests first: one new test with 11 commands that must go through and 12 that must still be refused. 16 failed before the fix.
- Fixes in shellwrite.py:
  - `git checkout` without `--` takes a word as a path only when it exists on disk, after `--` every word, and `-b`/`-B`/`--orphan` and `restore --source`/`-s` values are skipped;
  - `-t` is read only for cp, install and ln, also in a cluster like `-rt`;
  - `if`, `elif`, `while` and `until` are dropped as wrappers, and `sudo`, `env` and `nice` option values are skipped.
- Fixed shellwatch.py's docstring. Updated DECISIONS, with the escape written there.
- Wrote the approved reviewer line into the clone's `.claude/agents/reviewer.md`, merged into the existing sentence about code that reads shell commands. It goes to slice 3 in this patch.
- `./test` passes 6 of 7 (the git-hooks check can't pass in a clone) after one ruff fix.
- I started a fresh agent, briefed with the clone's reviewer.md (new line included), to fix-check round 2 only. It's still running; I don't have its result.

**Files changed:** this entry. Outside the repo: the scratch clone.

**Where it stands:** round 2 is waiting on its fix check, and the patch goes to slice 3 on batch 4's sha once that's pushed. This is the last round I can run on this problem: if the check finds more, I stop and report.
