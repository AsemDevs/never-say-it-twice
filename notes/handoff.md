# Handoff

Written by /checkpoint on 6 Dec 2026, after unit 3 (slice 1's core pieces) and the escape rule.

## Where we are

- **Slices:**
  - **Slice 1 (a correction, remembered next session): in progress.**
    - Unit 3 is done: the core pieces, pure functions with tests.
    - Unit 4 is next: the hooks wired in.
    - Unit 5 follows: the plugin-arm eval.
    - Latest graded result, control arm only: **fail** on a, b and c, as it must (below). The plugin arm hasn't run.
- **Next-slice candidate:** none yet. The six-job eval set hasn't been built or run.
- **Finishing:**
  - README: still the brief.
  - `/simplify` pass: not started.
  - Demo video: not started.
  - `./check` clean: no. README.md is still the brief, and three old work-log entries hold a personal path, which the person chose to leave.
  - `check.yml` back on `push`/`pull_request`: not yet. It runs only on `workflow_dispatch` until `./check` is clean.
  - Separate Haiku check: not started.
  - Extensions: the person picks them once the six jobs are done.
  - Owner name: done.
- **`solution/`:** `.claude-plugin/plugin.json` and `hooks/nsit/` (`scrub`, `tags`, `store`, `nominate`). No `hooks.json`, launcher or entry point yet.
- **Deadline:** Wed 9 Dec 2026, 09:00 CET. It is for scoping only: if something won't fit, stop and ask the person what to cut.

## Done since the last checkpoint, with proof

Every commit went through the pre-commit gate, with `./test` passing. Everything up to `a722976` is pushed, with the person's approval each time. On each pushed commit, `gh` showed a successful run, and every check listed passed.

- **`3f07831` ci + docs:**
  - CLAUDE.md gained the unit-report rule.
  - The `continue-on-error` on CI's check job was later replaced in `d7fc377`.
- **`d7fc377` feat(plugin), unit 3:**
  - The scrubber (§15), the tag parser (only tags that close the reply count), and the rule store (§7, §8: ids, raw `state.json`, exact-duplicate refusal, safe text, broken `state.json` set aside, scope checked by the store itself).
  - Nomination: the frozen word list, the excerpt, the reminder.
  - 85 plugin tests in `tests/test_plugin_*.py`, fake secrets built at runtime in `tests/plugin_support.py`, and a Python 3.8 AST check.
  - `./check` moved to `.github/workflows/check.yml`, which runs on `workflow_dispatch` only. So a commit now lists only the three passing `test` checks.
  - **Reviewer:** 6 rounds, then nothing open. One should-fix went to the person after two failed rounds on the same scrubber rule; the person accepted it, erring on the safe side.
  - **Escapes:** 1, the store trusting its caller with the scope. The person found it, and the regression test is `test_unsafe_scope_is_refused_by_the_store_itself`.
- **`a722976` docs:**
  - CLAUDE.md's "Escapes" rule, with "unit report" defined.
  - `reviewer.md` merged one approved line: "code that writes files or state but leaves checking its input to its callers".
- **Word-list held-out test** (`tests/test_plugin_nominate_heldout.py`): the researcher wrote 30 prompts blind. 14 of 15 corrections hit and 0 of 15 tasks hit; the miss is "I'd rather you pin … than a tag".
- **Eval runs:** none this checkpoint. The latest are the control arm, `claude-sonnet-5-5`, one run each, all valid:
  - `20261206-job1-correction-a-control`: fail;
  - `20261206-job1-correction-b-control`: fail;
  - `20261206-job1-correction-c-control`: fail.

## Open

- `.worklog/2026-12-06T102727Z-escape-rule-pushed.md` is uncommitted. It goes in with this checkpoint.
- **CI annotation:** `actions/checkout@v4` and `actions/setup-python@v5` target the deprecated Node.js 20.
- **Known and accepted**, recorded in DECISIONS "Slice 1's build":
  - the scrubber's measured trade-off (7.4% and 4% of short random tokens survive after an unnamed key; consonant-heavy paths are over-redacted);
  - no lock on the store;
  - `store.py` holds a copy of the grader's `paths:` parser.
- **Known gaps, to add to DECISIONS "Known gaps" in unit 4** when the hooks exist: an unwritable project loses the rule, because §3's fallback is left out, and so does an unset `$CLAUDE_PLUGIN_DATA`.
- No reviewer findings are unresolved. No questions are waiting for the person.

## Decisions taken (all recorded)

- **DECISIONS "Slice 1's build"** (*mine*, plus the person's calls where marked): layout, tags, scope checks, duplicates, ids, area files, safe text, files, the scrubber and its accepted trade-off (the person's), excerpt, one-offs, the word list (frozen, never checked against a scenario; the person's), and the reminder.
- **DECISIONS Finishing:** `check.yml` goes back on `push` and `pull_request` once `./check` is clean (the person's).
- **CLAUDE.md** (the person's):
  - each unit ends with the gate's exit codes, reviewer findings, fix rounds and escapes;
  - a unit is done only when the pushed commit shows every check passing;
  - the escape rule.

## The approved plan for units 4 and 5

The person approved it on 6 Dec. Nothing from "Left out on purpose" goes in.

### Unit 4: hooks wired in, plus the grader field

**First step:** the `researcher` confirms from the docs:
- the exact `UserPromptSubmit` context output;
- that an exit-0 Stop with no output never blocks;
- that the Stop input has `last_assistant_message`;
- whether both events carry `prompt_id`.

If the docs confirm `last_assistant_message`, there is no fallback: a missing field is logged and nothing is kept. This also matches build checks 1 and 4. If they don't, Stop reads the last assistant text from `transcript_path`, in the format the researcher finds, and that gets a test.

**Files:**
- `solution/hooks/hooks.json`: `UserPromptSubmit` and `Stop` only, each `sh "${CLAUDE_PLUGIN_ROOT}/hooks/run.sh" <Event>`, with a short timeout.
- `solution/hooks/run.sh`:
  - the timed `python3 -c ''` check, uncached (§17, build check 6, the harness notes in `evals/README.md`);
  - stdin goes to the real call only;
  - the killer writes to `/dev/null`;
  - "Killed" is silenced;
  - the limit can be overridden by an env var with a plugin-specific name, for a fast hang test;
  - Python starts by script path with `-I`, and `main.py` puts its own package folder on `sys.path`, so a project's `json.py` or `nsit/` can't shadow the plugin;
  - **it always exits 0**, whatever Python returns.
- `solution/hooks/nsit/main.py`, the entry point:
  - It catches everything, writes a scrubbed one-liner to `$CLAUDE_PLUGIN_DATA/nsit.log` and stderr, and exits 0. With the data folder unset, the line goes to stderr only.
  - It also logs every `store.add` result's `note` and refusal reason.
  - The project root is `CLAUDE_PROJECT_DIR`, else the input `cwd`.
  - **UserPromptSubmit:** writes `nominate.excerpt`, the date and `prompt_id` to `sessions/<session_id>.json` in the data folder, and adds `nominate.REMINDER` on `nominate.hits`.
  - **Stop:**
    - uses the note only if its `prompt_id` matches the Stop input;
    - parses with `tags.parse`;
    - calls `store.add` once, with `said` set to the excerpt, so each changed rule file is written once per turn.
- `test`: `shell_syntax` also globs `solution/hooks/*.sh`.

**Tests, written first** in `tests/test_plugin_hooks.py`, driving `sh solution/hooks/run.sh <Event>` with fake payloads, a temp project and a temp data folder:
- **Prompt:**
  - the excerpt is saved;
  - a hit prints the reminder in the confirmed shape;
  - a non-hit prints nothing.
- **Stop:**
  - a tag writes the rule and `state.json`, with `said:` carrying the excerpt;
  - a stale `prompt_id` → nothing is kept, and that's logged;
  - no tag, a bad tag or a duplicate → no change.
- **Secrets:** a runtime-built secret, sent in a prompt and through a crash, never reaches the note, `nsit.log` or stdout.
- **Robustness:**
  - malformed stdin, an unwritable project, a crash → exit 0 and logged;
  - a planted `json.py` in the project isn't loaded.
- **Launcher:**
  - `python3` missing → exit 0;
  - a stub that hangs → killed within the limit, exit 0, no stray "Killed";
  - a stub that exits 2 → exit 0.
- `claude plugin validate` in `./test` covers `hooks.json`.

**Second commit in the unit, `feat(evals)`, before any run.** Tests go first, in `tests/test_evals_grade.py`.
- `grade.json` gains two recorded fields, neither of which affects the verdict:
  - `target_in_scope`;
  - `first_scope_touch`: the first session-2 Read, Edit or Write on a file matching the rule's scope, from `turnN.jsonl`.
- The scope itself is already in `checks.kept.scope`.
- The fields use a small glob matcher where `*` stays inside one folder and `**` crosses folders. Its limits are documented, because it may not match Claude Code's own `paths:` matching exactly.
- Update DECISIONS "Slice 1's harness" and the `evals/README.md` grading bullet.

The reminder text and word list are already frozen. Never change them to make a scenario pass.

### Unit 5: the plugin-arm eval, then the records

- **The Haiku `--smoke` wiring run of variant a.** The person has approved it. It's graded `invalid` and never counts.
  - **What I can see:** the rule file and its `said:` in the snapshots, plus the turn JSONL. The data folder and `nsit.log` are in the profile, outside the read fence.
  - **If the wiring is broken:** stop, show what's visible, and ask before reading the data folder.
- **Ask 1:** variant a on `claude-sonnet-5-5`, then `evals/grade.py`.
- **Ask 2:** b, then c.
- **Stop rule:**
  - Any variant graded **fail or invalid** means stop and show its `grade.json`. Nothing is touched, rerun or recorded until the person answers.
  - The reminder, word list and hooks never change to pass this scenario. Any fix must work for any correction.
  - A b miss is a finding, not a reason to add words.
- **Variant b's scope record, written whatever b's verdict:**
  - what it records: the scope, `target_in_scope` and `first_scope_touch`;
  - it says that b doesn't settle the Unknowns row if the first scope-matching call was a Read of another file, or the scope was `*`;
  - DECISIONS' Unknowns row changes only if b settles it.
- **Records:**
  - `evals/README.md` gets the results row, the b record, and the leak scan extended to the plugin data folder.
  - Only the README is committed: `evals/results/` stays gitignored.
- **Then:** the person runs the leak scan. Trial folders and the plugin's session notes are cleaned up with their OK.

### Risks (for both units)

- **Only the reminder teaches the tag format, and only on a word hit.** A correction worded outside the list gets no reminder and keeps nothing.
- **Variant c ("for that one instead") reads like a one-off.** Claude may reasonably skip the tag there. That would be a fail with a reason, not a plugin bug.
- **A tag mid-reply or followed by a sentence** is refused (by design), and with no backstop that turn keeps nothing.
- **Too narrow a scope:** fail. A fix would be general reminder wording, which needs the person's OK.
- **Session 1 moving other call sites to `dispatch`** grades invalid. The reminder stays neutral about that.
- **Variant b may not answer the new-file question even if it passes:** see the b record.

## Next step

Unit 4, first step: brief the `researcher` with the four doc questions above, then write `tests/test_plugin_hooks.py`, red first.

First command: `./test`, to confirm the tree is green before starting.
