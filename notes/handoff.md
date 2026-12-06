# Handoff

Written by /checkpoint on 6 Dec 2026, after unit 4 (slice 1's hooks and the grader's scope fields).

## Where we are

- **Slices:**
  - **Slice 1 (a correction, remembered next session): in progress.**
    - Units 3 and 4 are done: the core pieces, then the hooks wired in, plus the grader's scope fields.
    - Unit 5 is next: the plugin-arm eval, then the records.
    - Latest graded result, control arm only: **fail** on a, b and c, as it must be. The plugin arm hasn't run.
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
- **`solution/`:**
  - `.claude-plugin/plugin.json`;
  - `hooks/hooks.json` (UserPromptSubmit and Stop, 10 s timeout);
  - `hooks/run.sh` (the launcher);
  - `hooks/nsit/` (`main`, `scrub`, `tags`, `store`, `nominate`).
- **Deadline:** Wed 9 Dec 2026, 09:00 CET. It is for scoping only: if something won't fit, stop and ask the person what to cut.

## Done since the last checkpoint, with proof

Every commit went through the pre-commit gate with `./test` passing. All three are pushed with the person's approval. CI on `5f92b6a57e72f33e54d01b4714f08af0c61ce0b4` passed all 3 jobs: test on ubuntu-22.04 with Python 3.8, on macos-latest and on ubuntu-latest.

- **`c17c1b1` refactor(plugin):** `store._write` became the public `write_file`.
- **`8bfcd21` feat(plugin): the hooks.**
  - **The researcher's doc facts** (recorded in DECISIONS "Slice 1's build", Hooks):
    - Stop has `last_assistant_message`, so there's no transcript fallback;
    - UserPromptSubmit's plain stdout on exit 0 is added as context;
    - Claude never sees an exit-0 hook's stderr;
    - `prompt_id` is a common field.
  - `tests/test_plugin_hooks.py` drives `run.sh` with fake payloads.
  - I checked two tests against broken copies of the launcher: without its subshell a "Killed" line appears, and without `-I` a planted `json.py` loads. Both tests catch it.
  - **Reviewer:** 4 rounds and 3 fix rounds, then nothing open. **Escapes:** 0.
- **`5f92b6a` feat(evals):** `checks.kept` gains `target_in_scope`, `first_scope_touch` and `scope_record_problems`. None of them affects the verdict.
  - **Reviewer:** 3 rounds and 2 fix rounds, then nothing open. The real bug it found was `./try-plugin`'s preamble crashing the transcript reader. It was reproduced red, then fixed. **Escapes:** 0.
  - The three control runs, regraded in memory, are still `fail`.
- **Eval runs:** none this checkpoint. The latest are the control arm, `claude-sonnet-5-5`, one run each, all valid: `20261206-job1-correction-{a,b,c}-control`, all `fail`.

## Open

- `.worklog/2026-12-06T122901Z-unit4-hooks-pushed.md` is uncommitted. It goes in with this checkpoint.
- **CI annotation:** `actions/checkout@v4` and `actions/setup-python@v5` target the deprecated Node.js 20.
- **Known and accepted**, recorded in DECISIONS "Slice 1's build":
  - the scrubber's trade-off;
  - no lock on the store;
  - `store.py`'s copy of the grader's `paths:` parser;
  - a partial write after an `OSError` midway, which leaves rules without their `state.json` entries. A later reader of `state.json` must allow for that.
- **Known gaps**, recorded: an unwritable project, or an unset or relative `$CLAUDE_PLUGIN_DATA`, loses the rule.
- **Unverified:** `prompt_id` on UserPromptSubmit is from the docs only. Unit 5's smoke run shows whether it's there. If it's missing, no note is saved, no reminder is shown and nothing is kept.
- **The person's working instruction (6 Dec), not for CLAUDE.md:** when checking CI, use the full sha from `git rev-parse HEAD`. `gh run list --commit` doesn't match a short sha.
- No reviewer findings are unresolved. No questions are waiting for the person.

## Decisions taken (all recorded)

- **DECISIONS "Slice 1's build", Hooks (unit 4)**, *mine*:
  - the doc facts;
  - the reminder as plain stdout;
  - the 10 s timeout;
  - the launcher (`-I -c ''` check in a subshell, `-I -B` real call, `NSIT_PYTHON_CHECK_SECONDS` 1–9, always exit 0);
  - the note (session id shape, `prompt_id` raw, absolute data folder, reminder only with a saved note);
  - the Stop `prompt_id` match;
  - the store checking its own date;
  - surrogates replaced on write;
  - the log contents;
  - the import guard;
  - the in-process crash test.
- **DECISIONS "Known gaps until SessionStart lands"**: the two new gaps.
- **DECISIONS "Slice 1's harness", Scope fields**, *mine*: the fields, the transcript reading and the glob matcher's limits. `evals/README.md`'s grading bullets match.

## The approved plan for unit 5

The person approved it on 6 Dec. Nothing from "Left out on purpose" goes in. **On 6 Dec the person also said: ask before any eval run.** That includes the Haiku smoke run the plan calls approved.

- **The Haiku `--smoke` wiring run of variant a.** It's graded `invalid` and never counts.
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

### Risks

- **Only the reminder teaches the tag format, and only on a word hit.** A correction worded outside the list gets no reminder and keeps nothing.
- **Variant c ("for that one instead") reads like a one-off.** Claude may reasonably skip the tag there. That would be a fail with a reason, not a plugin bug.
- **A tag mid-reply or followed by a sentence** is refused (by design), and with no backstop that turn keeps nothing.
- **Too narrow a scope:** fail. A fix would be general reminder wording, which needs the person's OK.
- **Session 1 moving other call sites to `dispatch`** grades invalid. The reminder stays neutral about that.
- **Variant b may not answer the new-file question even if it passes:** see the b record.

## Next step

Unit 5: ask the person to OK the Haiku `--smoke` wiring run of variant a. Nothing runs before they answer.

First command: `./test`, to confirm the tree is green. Then show the person the smoke command from `evals/run --scenario evals/scenarios/job1-correction.json --variant a --smoke --dry-run`, and ask.
