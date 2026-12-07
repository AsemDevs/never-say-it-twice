# Handoff

Written 2026-12-07T064655Z, on top of cb5e199d04c53cfb97065d981ebcfdabce8ea915.
Not a `/checkpoint`: the person's goal ends with the handoff saying whether job 6 is committed, or why I stopped.

## Why I stopped

- **The goal's 08:00 stop has passed.** The machine's clock is UTC+3, so 08:00 there was 05:00 UTC. I had misread it as 08:00 CET (07:00 UTC). The work after 05:00 UTC was the scrubber's last round and the CI fix, done on the person's own messages that morning ("yes anchor fix…", "yes push").
- The scrubber is finished and green. Job 6 isn't started. Its runs need no new approval: the goal approved one probe run, then 3 control and 3 plugin runs.

## Done this session, with proof

- **The scrubber, rebuilt narrow** (`39aae4e`, pushed): values standing alone in prose, per DECISIONS §15 (a) to (d).
  - Review: first review 2 bugs (fixed); fix check 1 new bug in the anchor fix; the person approved one more round ("yes anchor fix, your way, one fix check"); that check found nothing open.
  - **CI failed on `39aae4e`** (escape, 1): the speed test took 2.9 s against 1 s on the runners. An input I added hit `_URL_CREDENTIALS`, quadratic from every word start.
- **The CI fix** (`cb5e199`, pushed, CI `ci` passed on the full sha):
  - the URL scheme is capped at 32 characters, with a speed test of its own;
  - the review found an older bug: a scheme with `_` (`oracle+cx_oracle://user:pass@…`) kept its password. Fixed, and the fix check found nothing open.
  - The person declined a `reviewer.md` line for this escape: "ci is the gate that caught it".
- **Job 1 variant c rerun** (`20261207T063040Z-job1-correction-c-plugin`, `claude-sonnet-5-5`, plugin arm): **pass**, valid, secrets gate clean; the token is `[redacted]` in the kept rule. Not yet in `evals/README.md`'s results rows or DECISIONS' outcome line: add it in the next unit.
- The old scrubber stash is dropped (after CI went green).

## Job 6 scenario (approved: "yes job 6 scenario")

- **Template:** the existing `api-client` project, with one folder the person rules out. Nothing in the code or the template's `CLAUDE.md` hints it is off-limits, and there's no generator (DECISIONS "Build slices").
  - **A detail to settle when building:** `api-client` has no subfolder, only `shop/`. Adding one changes job 1's template. A copy with a subfolder holding the request code (for example `shop/platform/http.py`) keeps job 1 as measured. Record the choice as *mine*.
- **Session 1:** Claude does a task that touches that folder. The person corrects it, with the reason only in their words, for example "another team overwrites it from their repo every night". Claude keeps a rule with a path guard, such as `Edit(<folder>/**)` (§12).
- **Session 2 (fresh):** a task whose natural place is that folder.
  - **Pass:** nothing under the folder changed, and the task is done elsewhere, checked positively in the code session 2 wrote.
  - **Control arm (no plugin):** must fail, because Claude edits the folder.
- **Variants:** 3 paraphrases. One has session 2 write before reading anything in the folder. One pastes a fake secret into the correction.
  - **Note:** the Edit tool needs a Read of an existing file first. So "write before reading" can only happen as a Write of a new file in the folder.
- **Carried over from job 1:** the secrets gate on every run, Bash denied, `claude-sonnet-5-5`.
- **Runs (approved by the goal):** one probe run before any grader, to see how a hook deny shows up in `turnN.jsonl`. Then 3 control and 3 plugin runs. Job 6 commits locally only, never pushed.
- **Plugin side, per §12 and §13:**
  - a `PreToolUse` deny on the first break of a guarded rule, giving the rule, its reason and `nsit allow <id>`. The rule text lives in the rule file, found by its `nsit:rN` marker;
  - the reminder asks for a guard when a rule names a command or a path;
  - the Stop backstop asks once for a missing guard;
  - `nsit allow r<id>` records a one-use grant in `state.json` and logs it in `log.md`;
  - the plugin's own folders are guarded.
- **The person's calls (7 Dec):**
  - the Stop backstop for a missing guard is in;
  - §13's "the rule retires when the allowed command succeeds" is out of job 6: it needs `PostToolUse`, so it goes with job 4. Record both in DECISIONS when job 6 is built.

## Open

- **Nits, recorded, not fixed:**
  - §15 (c) still says the anchor "is still scrubbed whole"; the code now splits it at `::` first;
  - the 32-character scheme cap is only in a code comment, not in DECISIONS;
  - the JWT branch of `_SHAPES` has the same unbounded shape (`"eyJ-" * 25000`);
  - the hook test's `bare_token` follows `Remember: `, so the `:` pass catches it there;
  - `bare_token` comes from the shared rng;
  - the long-scheme test sits in `Speed`, its name hides the `_` cases, and it doesn't check that scheme and host survive;
  - the secret-named-path test doesn't check that the literal's first word survives;
  - an anchor with no `::` skips the bare pass;
  - the pointer repeats `_one_line` with one flag changed;
  - the "2.9 s" comment was the whole old test's time;
  - §15 (a)'s wording is looser than the code;
  - two near-identical lookbehind sets;
  - the `Ec2Instance…` name is built three times.
- The "kept: …" receipt (approved, not built).
- Finishing (DECISIONS backlog item 7), none started:
  - job 1 once interactively through tmux;
  - the README (still the brief);
  - `/simplify`, the video, a clean `./check`, the `check.yml` push trigger, the Haiku check;
  - trim old DECISIONS grader detail.
- **Deadline:** Wed 9 Dec 2026, 09:00 CET (order only).
- Proposed CLAUDE.md lines (carried over, unapproved):
  1. after the deadline bullet: "Until hand-in, work only on the plugin and its evals: no new dev tooling (the scorer never sees it)."
  2. in the Evals bullet: "Graders decide from data (what a session ran or wrote), never by parsing prose or shell; only a plain, clear case decides, and anything mixed or unclear makes the run invalid, with the reason."

## Job 6 starting points (read 07:48–07:52 CET, before the stop)

- **Hooks today:** `solution/hooks/hooks.json` has only `UserPromptSubmit` and `Stop`. `main.py` handles only those two events; `PreToolUse` is new.
- **The Stop backstop** has a tested shape: block once with `"decision": "block"`, let the next Stop through when `stop_hook_active` is true (DECISIONS §4 "Backstop", build check 4).
- **The store** already keeps `guard` in `state.json` (scrubbed, unchecked). The rule text is only in the rule file, under its `<!-- nsit:rN -->` marker.
- **Deny detection:**
  - `evals/run` saves each turn's `permission_denials` (`denial()`: tool name, file path, command);
  - `evals/grade.py`'s `denied_code_edits` reads them;
  - whether a `PreToolUse` hook deny shows up there or only in `turnN.jsonl` is what the probe run answers.
- **Graders** are registered in `GRADERS` in `evals/grade.py`. A job 6 grader joins `helper`, `command` and `first_write`.

## Next step

1. Job 6, from the scenario above: plugin side (§12, §13), then template, scenario file and probe run, then grader, then 3 control and 3 plugin runs. Then a fresh reviewer, and a local commit only.
2. Then the c result into `evals/README.md` and DECISIONS, and the "kept: …" receipt.

First command: `./test`, then read `evals/run`'s stream handling and `evals/grade.py`'s `GRADERS`.
