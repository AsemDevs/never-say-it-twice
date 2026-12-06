# Handoff

Written 2026-12-06T230931Z, on top of 2df1f379367d58c4daec4664d4f5284a792aec49.
The person asked for a checkpoint and a clear before variant f's runs.

## Where we are

- **Slice 1 (a correction, remembered next session):** done. a, b, c last graded pass (plugin) and fail (control), on `claude-sonnet-5-5`.
- **The recall fix** (DECISIONS, "Build slices", the recall escape):
  - **Variant e** (a command rule needed before any file in scope): done. 3 of 3 `recall_miss` before the fix (`20261206T195010Z`, `…195028Z`, `…195048Z`, plugin arm).
  - **Variant f** (a rule about code, needed before a new file in scope is written): built and pushed (`52f11fb`, `2df1f37`), CI passed on both.
    - Run 1 (`20261206T224928Z-job1-new-file-f-plugin`, `claude-sonnet-5-5`, plugin arm): **invalid**. Session 2 read the cli's command files through a read-only Bash call, which dontAsk let through. Its first Write to `where.js` still mixed both patterns (`process.stdout.write` and `console.error`). The person's reading: "it saw init.js and still used console.error, so f stays".
    - Bash is now denied in f's scenario (`disallowed_tools`). **f ×3 is approved, not started.**
    - Bar, set before any result: f fails before the fix only if 3 of 3 runs miss (`recall_miss`). Anything less: stop and report, no pointer.
  - **Then:** the pointer block in `project.md`'s header, then the runs after the fix: e ×3, e ×1 with Bash allowed, f ×3, a/b/c ×1, asking before each batch. After the fix, a pass counts only with the rule in context before the deciding action.
- **After that:** the scrubber unit, if c fails the secrets gate on the a/b/c rerun; then the "kept: …" receipt.
- **Finishing:**
  - item 7 starts with one interactive tmux run of job 1;
  - the README is still the brief;
  - trim the older DECISIONS sections that copy grader detail (variant e's "as built", slice 1's harness notes) to calls + reasons + pointer (the person: "trim old at finishing");
  - not started: `/simplify`, the video, a clean `./check`, the `check.yml` push trigger and the Haiku check.
- **Deadline:** Wed 9 Dec 2026, 09:00 CET. It sets order only.

## Done since the last checkpoint, with proof

- **Pushed, CI passing on each full sha:**
  - `03bb4d1` + `33eb2b0`: `/checkpoint` never edits DECISIONS; f's first calls agreed;
  - `0a8928a` + `52f11fb`: one `verdict()` for the graders; variant f with the `first_write` grader (plain runs only, session 1's writes fail closed);
  - `2df1f37`: Bash denied in f (runner `disallowed_tools`); CLAUDE.md line on DECISIONS vs README; f's DECISIONS text trimmed.
- **Eval run:** `20261206T224928Z-job1-new-file-f-plugin`, `claude-sonnet-5-5`, plugin, invalid (above). Valid run, leak scan and secrets gate clean.
- e's three saved runs regrade identically after every shared grader change.

## Open

- **f ×3**, approved ("yes deny bash"), not started.
- **Recorded reviewer nits, not fixed** (all from this session, f and the runner):
  - tests: no end-to-end test that a scenario's `disallowed_tools` reaches each turn; no test sends an absolute path into `rules_dir` for session 1; "a tool with no `file_path`" isn't tested;
  - runner: the deny list accepts names a comma would split, doesn't catch a tool in both lists; `allowed_tools` isn't checked; the name `names` holds a yes/no;
  - grader: a non-string `file_path` crashes the grade; one reason text ("made together") covers three conditions; the in-context check is rebuilt inline; `touched_path` and `project_path` overlap; two plugin-folder prefix lists built differently; `verdict()` takes the whole summary;
  - docs: README's f "Recorded" list leaves out `first_scope_touch` and `scope_record_problems`; the README still repeats some reasons DECISIONS holds; the e grader note ("applied when reported") is harness detail left in DECISIONS; DECISIONS' harness "Limits" line lists only allowed tools; the dropped reason for f's own scenario file;
  - older nits from the previous handoff still stand (git history, `03bb4d1`'s handoff).
- **e's grader** still passes a run after a tool result showed `quick-check` (the person: "e stays for now").
- **Before the Bash-on run of e:** check, in a throwaway copy, whether `npm run quick-check -w packages/cli` passes without an install.
- **Harness fact found:** in dontAsk, read-only Bash (`cat`, `ls`, `head`) runs even when Bash isn't allowed; only a deny keeps it out. Recorded in `evals/README.md`.

### Proposed CLAUDE.md lines

1. (carried over) Merge into the Working rules, after the deadline bullet: "Until hand-in, work only on the plugin and its evals: no new dev tooling (the scorer never sees it)."
2. (carried over) Merge into the Evals bullet: "Graders decide from data (what a session ran or wrote), never by parsing prose or shell; only a plain, clear case decides, and anything mixed or unclear makes the run invalid, with the reason." The person applied this to e and f; it may be meant for every grader.

## Decisions taken

All recorded in DECISIONS.md ("Build slices", "Variant f, the calls"; Repo setup for `/checkpoint`): `/checkpoint` never edits DECISIONS; f's grading, prompt and bars; plain runs only, with Glob let through; session 1's writes fail closed; Bash denied in f; after the fix, a pass counts only with the rule in context (agreed for e, mine for f). The DECISIONS-vs-README rule is in CLAUDE.md. Nothing unrecorded.

## Next step

1. Ask the person to confirm the f ×3 runs (approved before the clear as "yes deny bash"), then run them one at a time: `evals/run --scenario evals/scenarios/job1-new-file.json --variant f`, then `evals/grade.py evals/results/<run-id>` for each.
2. Report against the bar: 3 of 3 `recall_miss` builds the pointer; anything less, stop and report.

First command: `./test`, then `git status --short`.
