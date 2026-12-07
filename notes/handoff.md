# Handoff

Written 2026-12-07T140022Z, on top of 0e76c832704b4e4beace9c60dcebba87d916a80c.
The person asked for a `/checkpoint` after the word-list unit landed with CI green, before job 3 starts.

## Where we are

- **Slice 1, job 1: done.** Latest reruns after the word-list widening, `claude-sonnet-5-5`, plugin arm: `20261207T134002Z` a, `…134026Z` b, `…134048Z` c, all pass (`grade.json`).
- **Slice 2, job 6: done.** Plugin reruns after the widening: `…134116Z` a, `…134154Z` b, `…134230Z` c, all pass. c missed before; it now keeps `Edit(shop/platform/**)`.
- **Done today, in order:**
  - Basics (`16f1b40`);
  - the scrubber hardening without its `.env` part (`bf81355`);
  - `check.yml` on push (`aa2301e`);
  - the word list widened (`0e76c83`).
  - CI is green on each; `check` now runs on every push.
- **The install check passed** in another session ("basics: install check"), with nothing to fix.
- **Job 4 is being built as a patch by that same session** ("job 4: learn from failures"). It lands here as its own unit: `./test`, one review, one fix check, commit, push. Job 3 and job 4 both touch `main.py`, `store.py` and `nominate.py`; whichever lands second resolves the overlap.
- **Order from here** (`notes/spec.md`, which wins on detail):
  1. job 3;
  2. job 4 when its patch arrives, then jobs 2 and 5;
  3. the four extensions, the replay last;
  4. Finishing;
  5. Hand-in.
  - If job 5 isn't pushed by 18:00 UTC on 8 Dec, stop and tell the person. The deadline is 08:00 UTC on 9 Dec.
- **Finishing:** nothing started. The list is in the spec. It now includes:
  - the project's `.env` values, as a table test (the last version is in the trials folder's `env-values/`);
  - the secret-name parts' reach;
  - the widened word list's edges;
  - Basics' two README wording nits;
  - the two scrubber gaps;
  - the earlier items.

## Done since the last checkpoint, with proof

- `bf81355` feat(scrub), hardening.
  - Review: 3 bugs, all in the `.env` part. Two fix rounds each drew a new leak, the two-round rule stopped it, and the person chose to split it out (option 2).
  - Then 1 bug (a URL with an empty user), fixed; the fix check found nothing open.
  - CI run 47831283618 succeeded.
- `aa2301e` ci: `check.yml` on push and pull request. A run by hand (47831832311) passed first. CI: `ci` 47832401401 and `check` 47832401410 succeeded.
- `0e76c83` feat(nominate), word list widened.
  - Measured on a fresh blind set of 40 corrections and 40 tasks (`tests/test_plugin_nominate_fresh.py`):
    - test half 12 → 15 of 20 blind (16 counting `off limits`);
    - task false hits unchanged (2 of 20).
  - Six reruns, above, all pass.
  - Review and fix check: nothing open.
  - CI: `check` 47835737579 and `ci` 47835737452 succeeded.

## Open

- **Uncommitted, waiting for job 3's commit** (the person: "put it in the next commit"):
  - `.claude/agents/reviewer.md`: bugs and bypasses only, plus at most three notes; no nits; reads only the plugin code and tests its brief names;
  - `CLAUDE.md`: the approved reviewer line in Commits;
  - `DECISIONS.md`: "No nits" under "Lean reviews".
  - Three work-log entries are untracked.
- **Review process now** (DECISIONS, "Lean reviews"):
  - the reviewer reads only the changed files under `solution/` and `tests/`;
  - one review and one fix check per unit;
  - after the fix check, anything that neither leaks a secret nor breaks a job is a note and goes to Finishing;
  - no nits anywhere.
  - A unit with no plugin changes still gets a reviewer, told that, for the reviewed-tree check.
  - The commit gate refuses a tree changed after the verdict, so docs edits after a review need the fix check.
- **Spec upkeep:** when a unit lands, its spec section is cut to one line with the full sha, in the next unit's commit. The word-list unit had no spec section. The spec holds no approvals or the person's words.
- **Job 3** (spec, "Job 3"):
  - the scenario a to e is approved;
  - the staged files are in the trials folder's `staged-jobs-2-5/evals/` (the `ledger` template, `job3-scope.json`), though the spec still says "this session's scratch folder";
  - each job's checklist ends with its README part.
- **For the person:** five older work-log entries hold a personal path (`./check` WARN). They're theirs to settle before the repo goes public (Hand-in step 1).
- **Trials folder reads:** the Read tool refuses files there; read them with `cat` (the person's instruction).

### Proposed CLAUDE.md lines

1. After the deadline bullet: "Until hand-in, work only on the plugin and its evals: no new dev tooling (the scorer never sees it)."
2. In the Evals bullet: "Graders decide from data (what a session ran or wrote), never by parsing prose or shell; only a plain, clear case decides, and anything mixed or unclear makes the run invalid, with the reason."
3. In the Files bullet: "Read only inside the repo and the trial folders, never elsewhere on the machine."
4. In "No 'done' without proof": "Tests never depend on the person's PATH or machine: build what they need (a temp bin folder, fake files) in the test."
5. In the Evals bullet's "ask the person before any run": "…; once the person approves a job's scenario, that one yes covers its probe run and its 3 control and 3 plugin runs."
6. In the Files bullet: "When the Read tool refuses a file in the trials folder, read it with plain `cat`; the person approves the prompt." (The person said it again on 7 Dec: "the read tool is blocked in that folder, use bash there".)
7. In the Commits bullet, after the reviewer line (new, 7 Dec): "One review and one fix check per unit, on the plugin code and tests it changed; after that, anything that neither leaks a secret nor breaks a job goes to the spec's Finishing list."
8. After the Commits bullet (new, 7 Dec): "When a unit lands, cut its spec section to one line with its commit (the next unit's commit, full sha); the spec holds no approvals and none of the person's words."

## Decisions taken

All recorded in DECISIONS.md (7 Dec):
- the five calls carried over from Basics;
- extension 2's counting;
- the install check run alongside, and its pass;
- job 4 as a patch;
- the spec rule;
- the lean reviews and no nits (uncommitted, in job 3's commit);
- the name parts to Finishing;
- the `.env` values split out (§15);
- the word list widened, ending the freeze (Word list, "Widened");
- the empty-user URL (§15).

None is unrecorded.

## Next step

Job 3, test-first:
- the reminder asks for the narrowest glob;
- `task="…"` and `moment="…"` in the tag;
- task and moment rules in their own file under `.claude/never-say-it-twice/`;
- `UserPromptSubmit` cue matching;
- the `project.md` pointer line per task rule;
- the moment deny once per session;
- the Stop block for `moment="stop"`;
- `SessionStart` for `moment="start"`;
- `rule_for` covering the new file.

Then move the `ledger` template and `job3-scope.json` in, run the probe, write the grader, and do the 5 + 5 runs. Commit the three uncommitted files with it.

First command: `./test`.
