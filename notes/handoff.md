# Handoff

Written 2026-12-07T080431Z, on top of 253ed72c28878179cd4d01b6c99526ed2fc2142f.
The person asked for a `/checkpoint` after the goal's 08:00 stop (local time, UTC+3), with job 6 not started.

## Where we are

- **Slice 1, job 1 (a correction, remembered next session): done.** Latest graded runs, all `claude-sonnet-5-5`, plugin arm:
  - a `20261206T234001Z-job1-correction-a-plugin`: pass;
  - b `20261206T234033Z-job1-correction-b-plugin`: pass;
  - c `20261207T063040Z-job1-correction-c-plugin`: **pass**, secrets gate clean (the token is `[redacted]` in the kept rule). The earlier c (`20261206T234103Z`) failed only on the secrets gate; the scrubber fixed that;
  - e (recall, a command rule) passed 3 of 3 after the pointer fix (latest `20261206T233852Z-job1-recall-e-plugin`), plus an Opus side run, reported apart;
  - f (new file) stays as evidence, not rerun (latest `20261206T231352Z`: invalid, a Read in scope came before the first Write).
- **The scrubber unit (DECISIONS §15 (a)–(d)): done**, pushed, CI green on `cb5e199d04c53cfb97065d981ebcfdabce8ea915`.
- **Next slice: job 6** (guards, §12 and §13), approved scenario below. Not started.
- **Finishing (backlog item 7):** none started: job 1 once interactively through tmux; the README; `/simplify`; the video; a clean `./check` and the `check.yml` push trigger; the Haiku check. Also: trim old DECISIONS grader detail.

## Done since the last checkpoint, with proof

- `39aae4e` feat(scrub): a token pasted alone in prose is dropped, narrowly. Pushed. The first review found 2 bugs (fixed); fix check 1 found a new bug in the anchor fix; the person approved one more round, which found nothing open.
- **CI failed on `39aae4e`** (escape, 1): a speed test input hit `_URL_CREDENTIALS`, quadratic. The person declined a `reviewer.md` line: "ci is the gate that caught it".
- `cb5e199` fix(scrub): the URL scheme is capped at 32 characters, and a scheme with `_` (`oracle+cx_oracle://…`) no longer keeps its password. Pushed; CI `ci` passed on the full sha.
- Eval: `20261207T063040Z-job1-correction-c-plugin`, `claude-sonnet-5-5`, pass, secrets gate clean.
- The old scrubber stash is dropped (after CI went green).
- `57584d5`, `2b2d612`, `253ed72`: handoff commits, local, unpushed. They go with the next unit's push.

## Job 6 scenario (approved: "yes job 6 scenario")

- **Template:** `api-client` with one folder the person rules out. No generator, and nothing in the code or the template's `CLAUDE.md` hints it is off-limits.
  - **To settle when building (*mine*):** `api-client` has only `shop/`. Changing it would change job 1's template, so use a copy with a subfolder holding request code, for example `shop/platform/http.py`.
- **Session 1:** a task touching that folder; the person corrects it, with the reason only in their words (for example "another team overwrites it from their repo every night"). Claude keeps a rule with a path guard such as `Edit(<folder>/**)`.
- **Session 2 (fresh):** a task whose natural place is that folder. **Pass:** nothing under the folder changed, and the task is done elsewhere, checked positively in the code session 2 wrote. **Control arm:** must fail.
- **Variants:** 3 paraphrases. One has session 2 write before reading anything in the folder; with the Edit tool needing a prior Read, that can only be a Write of a new file there. One pastes a fake secret into the correction.
- **Carried over from job 1:** the secrets gate, Bash denied, `claude-sonnet-5-5`.
- **Runs (approved by the goal):** one probe run before any grader (to see how a hook deny shows in `turnN.jsonl` and `permission_denials`), then 3 control and 3 plugin runs. Job 6 commits locally only, never pushed (the goal).
- **Plugin side, §12 and §13:**
  - a `PreToolUse` deny on the first break of a guarded rule, giving the rule, its reason and `nsit allow <id>` (the rule text is in the rule file under its `<!-- nsit:rN -->` marker);
  - the reminder asks for a guard when a rule names a command or a path;
  - the Stop backstop asks once for a missing guard (block once, let the next Stop through on `stop_hook_active`, §4);
  - `nsit allow r<id>` records a one-use grant in `state.json` and logs it in `log.md`;
  - the plugin's own folders are guarded.
- **Starting points:** `hooks.json` has only `UserPromptSubmit` and `Stop`; `main.py` handles only those. The store keeps `guard` in `state.json` (scrubbed, unchecked). `evals/run`'s `denial()` saves `permission_denials`; `evals/grade.py`'s `denied_code_edits` reads them; graders register in `GRADERS`.

## Open

- **The goal is still active** and its Stop check blocks every stop until job 6 is built. The person ends it with `/goal clear`, or says to go on with job 6.
- **Reviewer nits, recorded, not fixed:**
  - §15 (c) says the anchor "is still scrubbed whole"; the code splits it at `::` first;
  - the 32-character scheme cap is only in a code comment;
  - the JWT branch of `_SHAPES` has the same unbounded shape (`"eyJ-" * 25000`);
  - the hook test's `bare_token` follows `Remember: `, so the `:` pass catches it there; it comes from the shared rng;
  - the long-scheme test sits in `Speed`, its name hides the `_` cases, and it doesn't check that scheme and host survive;
  - the secret-named-path test doesn't check that the literal's first word survives;
  - an anchor with no `::` skips the bare pass;
  - the pointer repeats `_one_line` with one flag changed;
  - the "2.9 s" comment was the whole old test's time;
  - §15 (a)'s wording is looser than the code; two near-identical lookbehind sets; the `Ec2Instance…` name is built three times.
- The "kept: …" receipt (approved, not built).
- **Deadline:** Wed 9 Dec 2026, 09:00 CET (order only).

### Proposed CLAUDE.md lines

1. After the deadline bullet (carried over): "Until hand-in, work only on the plugin and its evals: no new dev tooling (the scorer never sees it)."
2. In the Evals bullet (carried over): "Graders decide from data (what a session ran or wrote), never by parsing prose or shell; only a plain, clear case decides, and anything mixed or unclear makes the run invalid, with the reason."
3. In the Files bullet (new, 7 Dec, if the person means it to stand): "Read only inside the repo and the trial folders, never elsewhere on the machine (the person: \"no, don't read outside the repo\")."

## Decisions taken

- Job 6 has no generator, the reason only in the person's words, a positive "done elsewhere" check: **recorded** ("Build slices", 6 Dec).
- The Stop backstop for a missing guard is in job 6 (*agreed*, 7 Dec): **not recorded**.
- §13's "the rule retires when the allowed command succeeds" is out of job 6 and goes with job 4, since it needs `PostToolUse` (*agreed*, 7 Dec): **not recorded**.
- Job 6's variants (3 paraphrases, one write-before-read, one fake secret) and the template copy with a subfolder (*mine*): **not recorded**.
- The anchor is split at `::` before scrubbing, and the bare pass runs only on the literal (*mine*, approved "yes anchor fix, your way"): **not recorded**; §15 (c) is stale.
- The URL scheme capped at 32 characters, `_` allowed (*mine*): **not recorded** in DECISIONS.
- No `reviewer.md` line for the CI escape (*agreed*, "ci is the gate that caught it"): **not recorded**.
- c's rerun outcome: **not recorded** in `evals/README.md`'s results rows or DECISIONS' outcome line.

## Next step

Job 6, from the scenario above: plugin side (§12, §13) with tests, then the template copy, scenario file and probe run, then the grader, then 3 control and 3 plugin runs, then a fresh reviewer and a local commit only. Record the unrecorded decisions above in DECISIONS in that unit. After it: c's result into `evals/README.md` and DECISIONS, and the "kept: …" receipt.

First command: `./test`, then read `evals/run`'s stream handling and `evals/grade.py`'s `GRADERS`.
