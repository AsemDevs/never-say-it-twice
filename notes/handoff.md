# Handoff

Written by /checkpoint on 6 Dec 2026, at the end of the "slice 2: reviewed-tree check" session. The person's call: the recall fix happens in a fresh session.

## Where we are

- **Slice 1 (a correction, remembered next session): done, but with an escape** (below).
  - Latest graded results, `claude-sonnet-5-5`, one run each.
  - Plugin arm, pass on a, b and c: `20261206T131158Z`, `…131230Z`, `…131309Z`.
  - Control arm, fail on a, b and c: `20261206T131411Z`, `…131433Z`, `…131454Z`.
- **The recall escape** (DECISIONS, "Build slices", the person's calls later on 6 Dec):
  - **What happened:** the person tried the plugin on their own public project, OpenPlanr, interactively. A rule about how to run the CLI tests was kept, scoped to `packages/cli/**`. It never loaded in session 2, and Claude suggested the run the person had ruled out.
  - **The cause, confirmed** on the person's transcript (no load of the rule file, Bash calls only, no Read):
    - a command rule landed in a scoped file, though §2 puts command rules in `project.md`;
    - the reminder (`nominate.py:21`) asks only for "the files the rule applies to";
    - `store.py` files a rule wherever the tag's scope says.
- **Next slice:** the recall fix (Next step).
- **Finishing:** unchanged. Item 7 starts with one interactive tmux run of job 1. The README is still the brief. `/simplify`, the video, a clean `./check`, the `check.yml` push trigger and the Haiku check are not started.
- **Deadline:** Wed 9 Dec 2026, 09:00 CET. It sets order only.

## Done since the last checkpoint, with proof

`./test` passed at every commit, through the pre-commit gate, which now also needs a reviewer stamp.

- **`755a066` feat(dev): reviewed-tree check.**
  - Reviewer: 7 rounds. The last found no bug or bypass, and the tree was stamped.
  - Pushed. CI passed all 3 jobs on its full sha.
- **`40fc3b8` docs:** the person's calls.
  - §12: guarded rules are denied on the first break.
  - Job 6 has no generator.
  - The recall escape: its cause, the approvals, why job 1's eval missed it, and proposed eval-setup changes.
  - The tag stays visible as a receipt.
  - Two CLAUDE.md lines and the reviewer line.
  - Reviewer: 3 rounds, the last nothing open.
- **`4698dfe` docs: checkpoint handoff** (the earlier one).
  - Pushed with `40fc3b8`. CI passed all 3 jobs on `4698dfe`'s full sha.
  - `907c948`, `cff60b4` and `ed2573c` were pushed earlier with no CI run of their own, because a push runs CI on its tip only.
- **Recall repro runs:**
  - `repro-recall-plugin` and `repro-recall-plugin-2`: `claude-sonnet-5-5`, `-p`, plugin arm, valid, leak scan clean, ungraded.
  - One interactive tmux run on Opus 5.5 in auto mode, with the person's exact prompts, approved by the person.
  - None reproduced the miss: each session 2 happened to read a file in scope.
  - The trial folders are deleted.

## Open

- **The person's review rule:** nits are recorded, not fixed, and a unit commits on the first round with no bug or bypass. It's in CLAUDE.md and `reviewer.md`.
- **Recorded nits, not fixed:**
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
    - job 6's eval proposals have no decision point;
    - §7's state list lacks the `nsit allow` grants.
  - **CLAUDE.md:** the Commits bullet is long, and "enforces" overstates the edit and push parts.
  - **reviewer.md:** the new line is broad, and would also flag §5 and §11, which leave the call to Claude on purpose.
- **The eval-setup changes for jobs 2–6 are proposals.** Each job's pass bar is restated when its scenario is shown to the person.
- **Uncommitted:** work-log entry `…182735Z-push-checkpoint.md`, plus this checkpoint's handoff and entry if the commit below didn't happen.

### Proposed CLAUDE.md lines

The person already asked for this one to go into the next unit's commit:

1. **Tighten the public-repo bullet** "names except the repo owner's; other projects;" to: "private or client names and projects (the repo owner's own public projects, such as the OpenPlanr demo, are fine)". Source: the person, 6 Dec: "openplanr is my own public project and the demo runs on it, so naming it is fine… the rule means private and client names".

## Decisions taken

- **Recorded in DECISIONS:**
  - the reviewed-tree check with A3;
  - the nits rule;
  - first-break denial;
  - no generator for job 6;
  - the recall escape and its approvals;
  - the receipt.
- **Not in DECISIONS, and doesn't need to be:** naming OpenPlanr is fine. It's a CLAUDE.md wording change, proposed above.

## Next step

1. **Job 1 variant e:**
   - a command rule needed before any file in scope is touched;
   - the template's `CLAUDE.md` names a competing command;
   - session 2 asks how to check a change, answerable without opening a file.

   Build it, then run it three times on `claude-sonnet-5-5`. The person already approved those runs. It must fail for this reason: the rule isn't loaded before the reply. It is reported apart from the 2-of-3 bar.
2. **The fix:** `store.py` routes command rules to `project.md` whatever the scope, the reminder asks for that, and a regression test covers it. Then rerun variant e.
3. **The tag** as a short "kept: …" receipt.
4. **In that unit's commit:** the CLAUDE.md naming line above.

First command: `./test`, then `git log --oneline -3`.
