# Handoff

Written at the checkpoint on 6 Dec 2026, at the end of the "slice 2: reviewed-tree check" session. The person's call: the fix happens in a fresh session.

## Where we are

- **Slice 1:** done. Its job 1 eval passed 3 of 3, but the person's own trial found an escape (below).
- **Reviewed-tree check:** done and pushed as `755a066`. CI passed all 3 jobs on its full sha. The three commits pushed with it (`907c948`, `cff60b4`, `ed2573c`) got no CI run of their own, because a push runs CI on its tip only.
- **Docs commit `40fc3b8`:** committed locally, **not pushed**. It records:
  - §12: guarded rules are denied on the first break;
  - job 6 without a generator;
  - the recall escape;
  - the two CLAUDE.md lines;
  - the reviewer line.
- **Review rule (the person's, 6 Dec):** nits are recorded, not fixed, and don't block the verdict. Commit on the first round with no bug or bypass. Both `reviewer.md` and CLAUDE.md say so. Agent definitions load at session start, so a fresh session gets the new reviewer.md.
- **Deadline:** Wed 9 Dec 2026, 09:00 CET. It sets order only.

## Blocked on the person before the next push

A work-log entry committed in `40fc3b8` (`.worklog/…174755Z-reviewed-tree-commit-recall-repro.md`) names the other project and trial folder names outside "Their words". That breaks the public-repo rule. The work log is append-only, so the entry can't be edited. The person decides how to handle it before anything is pushed.

## The recall escape (DECISIONS, "Build slices", the person's calls later on 6 Dec)

- **The cause, confirmed on the person's transcript** (no load of the rule file, Bash only):
  - a command rule was kept in a scoped rule file, though §2 puts command rules in `project.md`;
  - the reminder (`nominate.py:21`) asks only for "the files the rule applies to";
  - `store.py` files a rule wherever its scope points;
  - a scoped rule loads only after a file-tool touch of a matching file.
- **My repros** (results in `evals/results/repro-recall-plugin*`, gitignored; the trial folders are deleted): three runs, none reproduced the miss. Each session 2 happened to read a file in scope.
- **Approved, in this order:**
  1. **Job 1 variant e:** a command rule needed before any file in scope is touched, with a competing instruction in the template's `CLAUDE.md`. Show it fails **three runs on `claude-sonnet-5-5`** before any fix. It is reported apart from the 2-of-3 bar.
  2. **The fix:** `store.py` routes command rules to `project.md` whatever the tag's scope, the reminder asks for that, and a regression test covers it. Rerun variant e.
  3. **The tag** reads as a short "kept: …" receipt.
- **Proposals, not yet agreed** (DECISIONS): eval-setup changes for jobs 2–6.

## Recorded nits (not fixed)

- **review_marker.py:**
  - `start()` looks up the marks folder twice;
  - `stop()` does its git lookups before its `try`;
  - `start()` catches only git's error;
  - two places still say "only when nothing is open".
- **DECISIONS:**
  - §12 still says "counted";
  - the first-break reason covers path guards only;
  - the scoped-loading claim goes beyond what was tested;
  - "the fix" and "shown to fail" read as done;
  - job 6's proposals have no decision point;
  - §7's state list lacks the `nsit allow` grants.
- **CLAUDE.md:** the Commits bullet is long, and "enforces" overstates the edit and push parts.
- **reviewer.md:** the new line is broad. It would also flag §5 and §11, which leave the call to Claude on purpose.

## Next step

1. Ask the person about the work-log entry, then push `40fc3b8` and this checkpoint. Check CI on the full sha.
2. Build variant e and run it three times on `claude-sonnet-5-5`. The person already approved those runs ("prove e fails first, three runs on sonnet").
3. The fix, with a regression test, then a variant e rerun. Then the receipt.

First command: `./test`, then `git log --oneline -3`.
