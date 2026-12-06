# Handoff

Written 2026-12-06T213312Z, on top of 03bb4d1cca515288225c42f7a438a68209719cf5.
The person asked for a checkpoint and a clear before building variant f.

## Where we are

- **Slice 1 (a correction, remembered next session):** done. a, b, c last graded pass (plugin) and fail (control), on `claude-sonnet-5-5`.
- **The recall fix** (DECISIONS, "Build slices", the recall escape: "the fix, revised" and "variant f"):
  - **Unit 1, variant e (a command rule needed before any file in scope):** done, pushed in `d8c5c6d`, CI passed. Latest graded: **3 of 3 `recall_miss` before the fix** (`20261206T195010Z`, `…195028Z`, `…195048Z`, plugin arm), regraded on `03bb4d1`.
  - **Unit 2, in progress:**
    - Done: `03bb4d1` refactor, which split `context_before` out of `tried_commands` in `evals/grade.py`. Reviewed, committed, **not pushed**: it goes with unit 2's push.
    - Next: variant f, a rule that isn't a command. A new cli command file is written without opening anything in `packages/cli`, and graded on session 2's first Write. My calls on how, and the bars, are in DECISIONS under variant f, marked *mine*, not yet shown to the person.
    - Then the pointer block in `project.md`'s header, then the runs after the fix.
- **After that:** the scrubber unit, if c fails the secrets gate on the a/b/c rerun; then the "kept: …" receipt.
- **Finishing:**
  - item 7 starts with one interactive tmux run of job 1;
  - the README is still the brief;
  - not started: `/simplify`, the video, a clean `./check`, the `check.yml` push trigger and the Haiku check.
- **Deadline:** Wed 9 Dec 2026, 09:00 CET. It sets order only.

## Done since the last checkpoint, with proof

- **Pushed, each with CI passing on its full sha:**
  - `d8c5c6d`: variant e and the plain-command grader;
  - `73ea928` and `c0641e2`: CLAUDE.md read-by-range, the handoff header, and the commit-message rule;
  - `1bb02a0`: the reply ending, the handoff as a snapshot, the person's unit 2 calls, and two `reviewer.md` lines.
- **Local:** `03bb4d1`, the refactor above.
- **No new eval runs.**

## Open

- Building variant f: nothing written yet (scenario, grader, tests).
- **Recorded nits, not fixed:**
  - **Grader:**
    - `right`/`wrong` are applied with `search`, so only anchored patterns keep them exact;
    - `UNCLEAR` is a word list;
    - the `if trim` guard is dead;
    - `re.compile(mentions)` happens twice;
    - the name `before` reads like an index;
    - `context_before`'s docstring describes its one caller;
    - `grade_command` doesn't check the spec's keys before using them;
    - older ones: a copied verdict ladder, two transcript walks, `rule_files` repeating `find_rule`, and the turn-1 check reading prose.
  - **Docs:**
    - the checkpoint skill's closing line overlaps CLAUDE.md's Waiting on you / Next rule;
    - "keep it short" is in both CLAUDE.md and the skill;
    - DECISIONS' pointer wording leaves out searching;
    - "§2 changes" doesn't name the §1 wording it would touch;
    - f isn't linked to variant d;
    - the scenario's `about` for e is stale;
    - "(say "yes push")" can be misread;
    - slice 2's list is in git history, in `43a4731`'s handoff.
- **Before the Bash-on run of e:** check, in a throwaway copy, whether `npm run quick-check -w packages/cli` passes without an install. With Bash allowed, follow-up `npm` calls may void the run ("unclear anywhere"), so decide whether that rule needs the person's call before asking for the run.

### Proposed CLAUDE.md lines

1. Merge into the Working rules, after the deadline bullet: "Until hand-in, work only on the plugin and its evals: no new dev tooling (the scorer never sees it)." DECISIONS has it, under Repo setup.
2. Merge into the Evals bullet: "Graders decide from data (what a session ran or wrote), never by parsing prose or shell; only a plain, clear case decides, and anything mixed or unclear makes the run invalid, with the reason." The person may mean this for the command grader only.

## Decisions taken

- In DECISIONS:
  - the plain-command grader;
  - "no new dev tooling";
  - the unit 2 calls: the pointer, evals decide, fallback to the rule text, §2 only if the pointer passes, f must fail first, the runs after the fix;
  - the reply-ending rule and the handoff rule (these are also in CLAUDE.md and `reviewer.md`).
- Added now, *mine*: f's grading without a common-pattern check, the file-only prompt, and the bars (3 of 3 before; any miss after switches).

## Next step

1. Build variant f, eval only:
   - a variant in `evals/scenarios/job1-recall.json` if it fits the runner, else its own scenario file;
   - a grader in `evals/grade.py` that reuses `session_blocks`, `touched_path`, `rule_files` and `context_before`;
   - tests;
   - README and DECISIONS notes.
2. `./test`, the reviewer, commit.
3. Show the person f in a few lines, with the *mine* calls and the bars, and ask for f ×3 on `claude-sonnet-5-5` (plugin arm).

First command: `./test`, then `git status --short`.
