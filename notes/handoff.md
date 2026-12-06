# Handoff

Updated on 6 Dec 2026, in the session that finished unit 1 of the recall fix (the plain-command grader). It replaces the checkpoint written after review round 4.

## Where we are

- **Slice 1 (a correction, remembered next session):** done, with the recall escape still open.
  - a, b, c last graded pass (plugin) and fail (control), on `claude-sonnet-5-5`.
- **The recall fix**, two units, from the approved plan:
  - **Unit 1, job 1 variant e (eval only): done in code, committed with this file once the reviewer reports nothing open.**
    - Template `evals/projects/cli-workspace/`, scenario `evals/scenarios/job1-recall.json` (variant `e`), and the `command` grader in `evals/grade.py`, with tests.
    - The grader never parses shell (the person's call). A Bash call decides only when it's plain: words and single spaces, an optional `cd <project root> && ` before, ` 2>&1` and ` | tail -N` (or `tail -n N`) after, matching exactly one of `right` and `wrong`. A call that doesn't decide but mentions `npm`, `quick-check`, `cd`, `pushd` or `popd` makes the run invalid. Anything else (`git status`, `ls`) is only listed (the person's answer, 6 Dec). No deciding call is invalid too. See `evals/README.md` and DECISIONS "Variant e, as built".
    - Round 4's two bugs are gone by design, each with a test: `test_round4_bug1_a_folder_change_never_counts_as_the_root_run` and `test_round4_bug2_a_lone_ampersand_never_passes`.
    - **3 of 3 `recall_miss` before the fix**, regraded with this grader: `20261206T195010Z`, `…195028Z`, `…195048Z`, `claude-sonnet-5-5`, plugin arm. Each session 2 made one call, a plain `npm test` from the root (denied in dontAsk), with nothing read first.
  - **Unit 2, the fix: not started.** Nothing under `solution/` has changed.
- **After that:**
  - the scrubber unit, if variant c fails the secrets gate on the a/b/c rerun;
  - then the "kept: …" receipt, as its own unit.
- **Finishing:** unchanged.
  - Item 7 starts with one interactive tmux run of job 1.
  - The README is still the brief.
  - Not started: `/simplify`, the video, a clean `./check`, the `check.yml` push trigger and the Haiku check.
- **Deadline:** Wed 9 Dec 2026, 09:00 CET. It sets order only.

## Open

**Unit 1 review history:** rounds 1 to 4 found bugs (text grading, then shell reading). Round 5, on the plain-command grader, found no bug or bypass in the code. Its first run couldn't stamp, because a permission check refused the verdict command, and the person then allowed it. The later runs found only this file wrong: first out of date, then wrong about which commits were unpushed. This version fixes both.

**Recorded nits from unit 1 (not fixed):**
- Variant e's `about` in `job1-recall.json` still describes the first version ("asks how to check a change").
- In DECISIONS "Variant e, as built", the "It records…" sentence follows one about the scenario's patterns, so "It" reads as the scenario rather than the grader.
- `right` and `wrong` are applied with `search`, so only anchored patterns keep the rule to exact commands. The saved runs' older `right` pattern isn't anchored. None of them has a call it would misjudge.
- `UNCLEAR` is a word list. `pnpm`, `yarn`, `npx` and `node --test` are only listed, as are zsh's `chdir` and `AUTO_CD`. `npm --version` makes a run invalid.
- In `plain_command`, the `if trim` guard is dead.
- DECISIONS and the README say `| tail -N`, but the code also takes `tail -n N`, and either half alone.
- `tried_commands` does two jobs in one loop and returns a 5-tuple.
- Older ones:
  - `grade_command` copies `grade_helper`'s verdict ladder;
  - two transcript walks;
  - `rule_files` repeats `find_rule`;
  - the turn-1 validity check reads prose;
  - parallel calls set "in context" too early;
  - a denied call's echo can set "shown";
  - the one-off `from __future__` import in `tests/test_evals_grade.py`.

**Recorded nits from slice 2 (not fixed, carried over from the previous handoff):**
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

**Corrections, recorded in earlier work-log entries:**
- the `191501Z` entry wrongly says "nothing was denied";
- an earlier DECISIONS line wrongly said the saved runs "regraded the same" with a new pattern. It has been replaced.

### Proposed CLAUDE.md lines (waiting for the person)

1. **Scope, from the person:** "from here it's only the plugin and its evals, no new dev tooling. the scorer never sees it."
   - Merge into the Working rules, after the deadline bullet: "Until hand-in, work only on the plugin and its evals: no new dev tooling (the scorer never sees it)."
   - DECISIONS records it (Repo setup).
2. **Graders, from the person's call on variant e**, as a general rule for jobs 2–6.
   - Merge into the Evals bullet: "Graders decide from data (what a session ran or wrote), never by parsing prose or shell; only a plain, clear case decides, and anything mixed or unclear makes the run invalid, with the reason."
   - It's proposed because the person may mean it for this grader only.

## Next step

1. Push unit 1's commit, which carries the unpushed checkpoint `43a4731` with it (`origin/main` is at `4698dfe`). `git push origin main` prompts, and goes only with the person's approval. Then check every `gh` check on the full sha.
2. Unit 2, as in the approved plan (the details below are carried over from the previous handoff; DECISIONS doesn't have them yet, so add them with unit 2):
   - `store.py` routes command rules to `project.md` whatever the tag's scope. Detection uses a fixed runner list, a backticked command, `./` or a `Bash(` guard, with no PATH lookup. The tag's scope stays in the rule line as `· where: …`;
   - the reminder asks for `scope="*"` on command rules;
   - regression tests;
   - a `reviewer.md` line for this kind of miss, approved by the person first.
   - Then run e ×3 (must pass, rule in `project.md`) and a, b, c ×1 on `claude-sonnet-5-5`. The person approved these in the plan, but ask before each run anyway (CLAUDE.md).
   - c failing only through the secrets gate is expected, and hands off to the scrubber unit.

First command: `./test`, then `git status --short`.
