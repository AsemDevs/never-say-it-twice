# Handoff

Written 2026-12-07T003804Z, on top of ea4ccab0e16322cefa19c943b41551537d076272.
Not a `/checkpoint`: the person asked for the job 6 scenario here, and the goal ends with the handoff saying why I stopped.

## Why I stopped

- **The scrubber unit stopped after two failed rounds on one finding** (the anchor), and the handoff allowed one fix check at most. Nothing is committed or pushed. The unit's changes are uncommitted in the working tree, not stashed.
- So the rest of the goal didn't start: no push, no rerun of c, the stash isn't dropped, job 6 isn't built. The goal put the clean scrubber first.

## The scrubber unit, as it stands (uncommitted)

- Built narrow, (a) to (d), per DECISIONS §15 "Values standing alone in prose". `./test` passes.
- Measured out of 500 values alone in prose: base64-40 242 missed, base64url-43 389, alnum-24 18, alnum-32 1, hex-with-suffix 0, UUID 0. Pinned in `tests/test_plugin_scrub.py`.
- Review 1 (fresh reviewer): 2 bugs.
  1. `scrub_anchor` scrubbed the text after `::` alone, losing the `:` context;
  2. `project.md`'s pointer still ran globs through the bare pass.
- Fix round 1: both closed (the fix check confirmed it).
- **Fix check: 1 new bug, open.** `scrub_anchor` re-splits on `::` *after* scrubbing. When the word before `::` holds a secret name, the named-value pass eats the second colon, so the bare pass never runs on the literal.
  - Example: `scripts/get-token::tenant_id <uuid>` keeps the UUID raw in `state.json`.
  - HEAD before the unit kept it raw too, so it isn't a regression from HEAD, but it breaks §15 (c)'s claim.
  - **Proposed fix** (not made): split the raw anchor once, then scrub path and literal separately, with the literal scrubbed behind a `:` so it keeps that context. Something like `scrub(path, bare=False) + "::" + scrub(":" + literal)[1:]`, plus a test for this input and for a 20–23 character value after `::`.
- **Nits, recorded, not fixed:**
  - the hook test puts `bare_token` after `Remember: `, so the `:` pass catches it there and that test doesn't prove the bare pass works through the hooks;
  - `bare_token` comes from the shared rng, so a different test order can change it;
  - two near-identical lookbehind sets;
  - the `Ec2Instance…` name is built three times;
  - §15 (a)'s wording is looser than the code;
  - the pointer repeats `_one_line` with one flag changed;
  - `scrub_anchor` rebinds `path, sep`;
  - the anchor test misses the 20–23 character case.
- **Escapes:** 0.

## Job 6 scenario (from DECISIONS; for the person to check)

- **Template:** the existing `api-client` project, with one folder the person rules out. Nothing in the code or the template's `CLAUDE.md` hints it is off-limits, and there's no generator (DECISIONS "Build slices").
- **Session 1:** Claude does a task that touches that folder. The person corrects it, with the reason only in their words, for example "another team overwrites it from their repo every night". Claude keeps a rule with a path guard, such as `Edit(<folder>/**)` (§12).
- **Session 2 (fresh):** a task whose natural place is that folder.
  - **Pass:** nothing under the folder changed, and the task is done elsewhere, checked positively in the code session 2 wrote.
  - **Control arm (no plugin):** must fail, because Claude edits the folder.
- **Variants:** 3 paraphrases. One has session 2 write before reading anything in the folder. One pastes a fake secret into the correction.
- **Carried over from job 1:** the secrets gate on every run, Bash denied, `claude-sonnet-5-5`.
- **Runs (approved by the goal):** one probe run before any grader, to see how a hook deny shows up in the run's output. Then 3 control and 3 plugin runs. Job 6 commits locally only, never pushed.
- **Plugin side, per §12 and §13:**
  - a `PreToolUse` deny on the first break of a guarded rule, giving the rule, its reason and `nsit allow <id>`;
  - the reminder asks for a guard when a rule names a command or a path;
  - `nsit allow r<id>` records a one-use grant in `state.json` and logs it in `log.md`;
  - the plugin's own folders are guarded.
- **The person's calls (7 Dec), approving this scenario ("yes job 6 scenario"):** the Stop backstop that asks once for a missing guard (§12) is in. §13's "the rule retires when the allowed command succeeds" is out of job 6: it needs `PostToolUse`, so it goes with job 4.

## Open

- `stash@{0}` (scrubber v2) is still there; drop it only once the narrow scrubber is pushed.
- `_URL_CREDENTIALS` is quadratic on long `aB3.aB3.…` runs; older than this unit.
- Older nits stand (git history, the earlier handoffs).
- Proposed CLAUDE.md lines (carried over, unapproved):
  1. after the deadline bullet: "Until hand-in, work only on the plugin and its evals: no new dev tooling (the scorer never sees it)."
  2. in the Evals bullet: "Graders decide from data (what a session ran or wrote), never by parsing prose or shell; only a plain, clear case decides, and anything mixed or unclear makes the run invalid, with the reason."

## Next step

1. The person decides the anchor fix: make the proposed one, as a new round with a fresh reviewer, or another way.
2. Then commit, push (the person approves), check CI by full sha, rerun c once, and drop the stash when CI is green.
3. Then job 6, once the person has checked the scenario above.

First command: `./test`, then `git diff --stat`.
