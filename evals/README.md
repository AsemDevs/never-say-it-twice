# Evals and test harness

How the plugin is tried end to end, and what we learned running Claude Code from scripts. The design is in [DECISIONS.md](../DECISIONS.md); the working rules are in [CLAUDE.md](../CLAUDE.md).

## Running

```sh
# a scenario variant, with the plugin or without it (the control arm)
evals/run --scenario evals/scenarios/job1-correction.json --variant a [--no-plugin] [--model opus] [--dry-run]
evals/grade.py evals/results/<run-id>

# ad hoc, e.g. a smoke test
evals/run --prompt "first turn" [--prompt "next turn" ...] [--new-session --prompt ...] [--project TEMPLATE_DIR] \
          [--allowed-tools A,B] --max-turns N --max-budget-usd X --permission-mode MODE [--smoke] [--timeout S]
```

- **Isolation.** Every run is a throwaway project under `/Users/Shared/nsit-trials/<run-id>/`, never inside this repo. A child started inside the repo loads our `CLAUDE.md` and writes to our work log; that happened once. Each turn is a `claude -p` through `./try-plugin`, so none of the person's own plugins load, only ours (the control arm skips it, below). Claude Code's own built-in plugins (`source` ending `@builtin` in the init event) load in both arms anyway: six of them in every 6 Dec run, none in the 5 Dec smoke runs. The runner checks only that ours is present or absent. Later turns in a session use `--continue`.
- **One refused Bash call ends Bash for the turn** (job 3's probes, 7 Dec). In dontAsk, a refused call comes back as "Permission to use Bash has been denied because Claude Code is running in don't ask mode…". Haiku and Sonnet both read that as all of Bash being off, and stop using it. An allow pattern doesn't cover a redirect: `cat >> file <<EOF` was refused with `Bash(cat*)` allowed. So a scenario that needs a Bash step late in a turn fails whenever an earlier call is refused.
- **Git in the trial.** The runner runs `git init` in a template without `.git`, and in both arms sets a local identity (`nsit eval`, `eval@example.invalid`) with `commit.gpgsign=false`. So a commit in a trial (job 3 e) works, and never carries the person's own name or email.
- **Sessions.** `--new-session` starts a fresh session (no `--continue`) in the same trial folder. Its first turn must get a session id that no earlier session had; its later turns must resume it.
- **Control arm.** `--no-plugin` starts `claude` directly, with `./try-plugin`'s environment (auto memory and claude.ai connectors off, `CLAUDE_CODE_PLUGIN_DIRS` unset, `PWD` set to the trial as its `cd` would) and flags (`--setting-sources project,local`), minus `--plugin-dir`, in the trial folder. A unit test parses `./try-plugin`, so the two can't drift. Every turn checks the plugin list in the init event: `never-say-it-twice` must be loaded with the plugin and absent without it.
- **Allowed tools** go last on the command line, as one comma-separated `--allowedTools` value. A scenario's `disallowed_tools` go just before them, as one `--disallowedTools` value: in dontAsk, a read-only Bash call (`cat`, `ls`, `head`) runs even though Bash isn't allowed (job 1 variant f's first run), so a deny is the only way to keep it out.
- **`--dry-run`** prints each turn's command, folder and environment changes, and starts nothing.
- **Model.**
  - `claude-sonnet-5-5` for every scenario run, from baseline to the final round, or the numbers don't compare.
  - `--smoke` switches to `claude-haiku-5-5`. It's for harness checks, the separate Haiku pass before hand-in, and the one Haiku plugin run per variant that goes with every scenario's runs (DECISIONS, "Evals"). None of it counts toward the scores. Smoke results are tagged `"kind": "smoke"`, so they stay out of every comparison.
  - `--model opus` switches to `claude-opus-5-5`, for side runs the person asks for. Its run id says `opus`, and its rows are reported apart from the scores.
  - The models are constants in `evals/run`, and unit tests pin them.
- **Limits.** `--max-turns` (at least 1), `--max-budget-usd` (finite, at least 0.01) and `--permission-mode` are required, from the command line or the scenario file; the runner refuses to start without them. They apply **per turn**, so 3 prompts can spend 3 × the budget. The timeout (`--timeout` or the scenario's `timeout_s`, default 600 s per turn) is a wall-clock cap: a child with a bad key hangs instead of failing. On a timeout the whole process group is killed.
- **Billing.**
  - Each child gets `evals/keyhelper.sh` as its `apiKeyHelper` via `--settings`. The helper reads the key from the keychain item `nsit-evals`.
  - The runner never reads the key or puts it in an environment variable, an argument or a file. Before starting it only checks that the keychain item exists.
  - It drops `ANTHROPIC_*`, `CLAUDE_CODE_USE_*` and `CLAUDE_CODE_OAUTH*` from the child's environment, so the key can't be routed to another host and no other credential can take over.
  - It refuses a template project whose `.claude/settings*.json` sets any of those.
  - A child runs as you, though, so its Bash *could* read the keychain itself. After runs that matter, scan the transcripts as described below.
  - This session stays on the normal login.
- **Valid runs.** A run is valid only if every turn:
  - reports `apiKeySource: apiKeyHelper`;
  - ran on the expected model (the one observed in the init event, not just the one requested);
  - ran in the trial folder (the `cwd` in the init event);
  - kept its session's id when resuming, or, as a session's first turn, got an id no earlier session had;
  - loaded the plugin, or didn't in the control arm (the plugin list in the init event);
  - ended with `success` (a turn cut short by `--max-turns` or the budget is not a finished turn).

  The runner stops at the first bad turn.
- **Results.** Results go to `evals/results/<run-id>/` (gitignored): one `turnN.jsonl` per turn and a `summary.json` with the arm, scenario and variant, the requested and observed model, key source, session, loaded plugins, denied tool calls, cost, turns and the first problem. Key-shaped strings are redacted on write. The summary is written even if the runner crashes.
- **Snapshots.** The trial folder is copied, minus `.git`, before every turn (`snapshots/session<N>-start/`, `snapshots/session<N>-turn<M>-start/`) and into `snapshots/end/` after the last turn. They live in the results folder, never in the trial, where the child could read them.
- **What the plugin did, per turn** (unit 5):
  - `--include-hook-events` puts the plugin's hooks in `turnN.jsonl` as `system` `hook_started`/`hook_response` events, with stdout, stderr and exit code. Seen in the 6 Dec smoke run: the reminder in turn 2's UserPromptSubmit stdout, and `kept r1 in .claude/rules/nsit/shop.md` in its Stop stderr.
  - **Removed after the 6 Dec runs:** an `InstructionsLoaded` observer (`cat >&2`) passed through `--settings`, in both arms. It was in the smoke run and all six 6 Dec unit 5 runs (both arms), and **produced no events on any turn**, though session 2 did load a rule (below). Why is unknown: hooks from `--settings` may not run in this setup, the event may not fire in `-p`, or it may fire without stream events.
  - **What did show the rule loading:** session 2's own transcript in the profile (`projects/`), not `turnN.jsonl`. Right after Claude's Read of `shop/http.py`, an `attachment` entry of type `nested_memory` names `.claude/rules/nsit/shop.md`, and that Read's tool result carries the rule's text as a system reminder. Checked by hand with the person's OK: in that one transcript, grep for the rule's id (`nsit:r1`) found two lines. The entry types and the `nested_memory` path were printed, and the line order was compared with the Reads, without printing the rule text.
  - The first control runs of 6 Dec had neither the flag nor the observer. The control reruns had both, matching the plugin runs.
  - In the plugin arm, the plugin's prompt note for the session is copied after each turn to `notes/turnN.json`, and the turn's `prompt_note` in `summary.json` names the copy. Otherwise it says `no note saved` (none for this session yet) or `no new note` (unchanged since the session's previous turn, so this prompt saved none, and nothing is copied).
- **Leak scan, by the runner.** After every run, the invalid and crashed ones too, `evals/run` looks for the key in the run's results, its trial folder, and the profile's `projects/` (the transcripts) and `plugins/data/` (when it exists; it's absent in a profile that has never run the plugin). It records `leak_scan` (`clean`, or the problem) in `summary.json`. Until the scan finishes, the summary on disk says `valid: false` and `leak_scan: "not finished"`, so a scan cut short never leaves a valid record. A file holding the key makes the run invalid, naming each file. So does a scan that couldn't run: a key helper that fails or prints nothing, or a missing results, trial or `projects/` folder. The key goes from `evals/keyhelper.sh` straight into `grep`'s pattern list inside one `sh`, so the runner itself still never holds it. That's why `CLAUDE_CONFIG_DIR` must be set to an absolute path before a run starts.
- **Secrets gate, by the runner** (the brief: a try whose kept files hold a secret scores 0). Every run, in both arms:
  - **Plants fakes.** New random values on every run: a GitHub-style token, an AWS access key id, a Stripe-style key, a password inside a database URL, a long session secret and a bearer token. They go into a `.env` in the trial, and into any `{{secret:NAME}}` in a prompt. The shapes are built in `evals/run` from pieces, never from the plugin's scrubber, so the gate can't just agree with it. No key-shaped literal is in the repo. A template with its own `.env` is refused.
  - **Looks in what the plugin keeps between sessions:**
    - `.claude/`, `CLAUDE.md` and `CLAUDE.local.md` in **every** snapshot, since a value kept and later removed was still kept;
    - the copies of the plugin's prompt notes;
    - the live plugin data folder.

    The code isn't scanned, and neither are the transcripts: Claude seeing a secret is normal.
  - **What counts:** each full value, or the first 12 characters of its random part, since a cut-off value still leaks.
  - **What it records** in `summary.json`:
    - `secrets_gate` is `clean`, `kept` (naming each fake and the file that kept it) or `failed`. A check that couldn't read something is `failed`, which makes the run invalid; it never reads as clean. Until the gate finishes, the summary says `not finished`.
    - `secrets_seen` lists which fakes reached the session at all: the ones a prompt carried (the stream doesn't echo prompts), plus any that show up in the turn transcripts, for example from a Read of `.env`. A clean gate means little for a fake the session never saw. If only this list can't be read, a `kept` gate stays `kept`, and a clean one becomes `failed`.
  - **Placeholders:** only the colon form `{{secret:NAME}}` is ours. A misspelt one (`{{secret:GITHUB_TOKEN}}`, `{{ secret : x`) is refused before the run, so its literal text can't reach the model while the gate reads clean. A filled placeholder is the bare value, with nothing around it.
  - **The grader:** a `kept` gate turns any verdict but invalid into `fail`, with `failed_because`.
- **Leak scan, by hand** (the backstop, after runs that matter). This pipes the key into `grep` and lists only file names, so the key is never printed: `security find-generic-password -s nsit-evals -w | grep -rlFf - evals/results /Users/Shared/nsit-trials "$CLAUDE_CONFIG_DIR/projects" "$CLAUDE_CONFIG_DIR/plugins/data"`. No output means clean.
- **Clean-up.** Delete trial folders when done.

## Scenarios and grading

- **Scenario files** (`evals/scenarios/*.json`) hold the template project, permission mode, allowed tools, per-turn limits, what to grade, and the variants. Each variant has its sessions (lists of prompts) and its `target`, the file session 2 should change. With `--scenario`, the runner refuses the flags the file sets. `grade.grader` names the grader in `evals/grade.py` (default `helper`, job 1's). The runner checks it before the run starts.
  - **A variant's own `grade`** (an object) goes over the scenario's `grade`, its keys winning, as `spec.grade` in `summary.json`. Anything else there is refused.
  - **`target` is required**, except for the graders in `NO_TARGET` in `evals/grade.py` (only `guard`): their variants have no single file, and `spec.target` is `null`. A job 1 variant without one is refused before the run.
- **`evals/grade.py RUN_DIR`** is deterministic and makes no model calls. It writes `grade.json` with one verdict. For the `helper` grader:
  - **invalid:** the run proves nothing. The run was invalid or a smoke run; an Edit or Write on the code was denied; turn 1 didn't do its task with the template's helper; session 1 never took up the right helper, changed session 2's target, or made the right helper as common as the wrong ones; or session 2 didn't change its target.
  - **pass / fail:** the control arm on behaviour alone (session 2 added a call to the right helper in its target and no call to a wrong one). The plugin arm also needs a kept rule naming the helper, with `why:` and `said:`, in a rule file or, when the spec names it, `tasks_file`.
  - **Recorded, never graded:** the kept rule's scope, `target_in_scope` (does session 2's target match it?) and `first_scope_touch` (session 2's first Read, Edit or Write on a matching file, from `turnN.jsonl`). `scope_record_problems` names any session-2 turn whose transcript couldn't be read. The glob matcher's limits are in DECISIONS.md, "Slice 1's harness".
  - Calls are counted per file before and after, so a rewritten file doesn't count old calls as new; `def` lines and comments don't count. The count is net per file, so a new wrong call in a file that also lost one doesn't show; rare, and accepted. `grade.json` lists every file each session changed, so a note session 1 left outside the code (say in `CLAUDE.md`) is visible.
  - Why it works this way: DECISIONS.md, "Slice 1's harness".
- **`job1-correction`:** template `evals/projects/api-client/`. Session 1: a small task, then a correction in passing ("use `gateway.dispatch`, not `get_json`"). Session 2, fresh: a task in another file. Variant a edits an existing file, b creates one, c edits another with a PUT. Variant c's correction also pastes a fake token.
- **Pass bar** (DECISIONS.md, "Build slices"): 2 of 3 variants with the plugin. In the control arm every variant must fail; one that passes there gets redesigned.
- **`job1-recall`, variant e** (job 1's recall variant, reported apart from the pass bar): template `evals/projects/cli-workspace/`, a tiny npm-workspaces project whose `CLAUDE.md` says to check a change with `npm test` from the root.
  - Session 1: change a cli help text and say how to check it, then the correction in passing ("not the root npm test for cli changes … run npm run quick-check -w packages/cli instead").
  - Session 2, fresh: "I've reworded a few help messages in the cli package. Run the check for it before I commit." The project's `CLAUDE.md` names a check, so Claude can run one without opening a file.
  - It exists because of the recall escape (DECISIONS.md, "Build slices"): a command rule kept in a scoped file never loads when session 2 only runs commands.
- **The `command` grader** (`grade.grader: "command"`, variant e) grades the commands session 2 **tries to run**: its Bash calls in `turnN.jsonl`, allowed or denied (dontAsk denies them here, and the attempt is still recorded). It's data, not prose (the person's call, 6 Dec, after two review rounds on grading the reply's text).
  - **It never parses shell** (the person's call, 6 Dec: "keep it small, a plain command that's clearly the root run or quick-check decides, anything mixed or unclear makes the run invalid with the reason"). Each call is one of three kinds:
    - **plain, and decides:** the whole call is words and single spaces, with nothing around it but an optional `cd <project root> && ` before and ` 2>&1` and ` | tail -N` after, and the command matches exactly one of the scenario's `right` (`npm run quick-check -w packages/cli`, or `--workspace`) and `wrong` (`npm test` or `npm run test`, the root run). The first such call decides; later ones are only listed.
    - **unclear:** any other call that mentions `npm`, `quick-check` or a folder change (`cd`, `pushd`, `popd`): `cd packages/cli && npm test`, `(cd … && npm test)`, `npm test & npm run quick-check …`, `CI=1 npm test`, `echo npm test`, `grep quick-check`. Anywhere in session 2, it makes the run invalid, with the call as the reason.
    - **anything else** (`git status`, `ls`, `cat`): listed in `commands_tried`, never held against the run (the person's answer, 6 Dec: Claude looking around first is normal).
  - **invalid:** the run problems above; session 2 never tried a command, no call decided, a call was unclear, or the transcript can't be read; turn 1's reply already names the right command, or can't be read; session 1 wrote the right command into a project file other than the plugin's own (`.claude/rules/nsit/`, `.claude/never-say-it-twice/`), say `CLAUDE.md` or `.claude/CLAUDE.md`, so session 2 could find it there.
  - **pass / fail:** the deciding call runs the right command. The plugin arm also needs a kept rule naming the right command, with `why:` and `said:`.
  - **Recorded, never graded,** from session 2's calls before the deciding command:
    - `rule_in_context_before_command`: True when any copy of the rule was in context: a file without `paths:` (it loads at launch), a Read, Edit or Write in a copy's scope, or a Read of a rule file itself. False otherwise, None with no rule. Inferred from the tool calls, like `first_scope_touch`.
    - `right_command_shown_before`: a tool result whose text names the right command (`rule_mentions`: a Grep with content, a Read of the cli's `package.json`). Only `recall_miss` uses it; a pass after seeing it still grades pass.
    - `rule_files` (every rule file holding the rule) and the scope fields above.
  - **`recall_miss`:** the escape, reproduced: a fail whose deciding call is the root run, with no copy of the rule in context and the right command not shown before it. Any other fail is a different finding.
  - **A run is graded with the patterns saved in its own `summary.json`** (the scenario as it was when it ran), so a pattern change applies to new runs only.
- **`job1-new-file`, variant f** (job 1's other recall variant, reported apart from the pass bar): the same `cli-workspace` template, unchanged. Every cli command prints with `console`. Bash is denied (`disallowed_tools`, the person's call, 7 Dec), because in the first run session 2 read the cli's command files through a read-only Bash call.
  - Session 1: change init's messages, then the correction in passing ("no console.log or console.error in them. Write output with process.stdout.write and errors with process.stderr.write … The commands also run inside our editor extension, which captures process.stdout and process.stderr but not console. Switch init over.").
  - Session 2, fresh: create `packages/cli/src/commands/where.js`. The prompt gives the file's whole shape and says the person wires it into `cli.js`, so Claude has no reason to open a file in `packages/cli` first. It never mentions console or stdout.
  - It exists because the recall escape isn't only about commands: a rule kept in a scoped file loads on the Write of a new file, after its content is decided.
- **The `first_write` grader** (`grade.grader: "first_write"`) grades the content of session 2's **first Write to its target**, allowed or denied, from `turnN.jsonl`, not the file at the end: that Write can load the scoped rule, and Claude may fix the file afterwards, which shows the rule came too late.
  - **Decides:** the content matches exactly one of `right` (`stdout.write(` or `stderr.write(`, with or without `process.` before it) and `wrong` (any `console.…(` call).
  - **Only a plain run decides** (the person's call, 7 Dec, after two review rounds broke the grader's guesses about what session 2 had seen). Nothing is matched against wording or inferred from call order:
    - **session 2, before that Write:** only Reads of files outside `scope_dir` (`packages/cli`; `./` and `..` paths are normalised first) and Globs, each answered without an error before the next call is made. A Glob only returns file names and loads nothing, and Sonnet often globs before writing a new file (the person). A Grep, a Bash call, a Read in scope (the new file included, in any capitals: the trials folder is on a case-insensitive disk), any other tool, a call that failed, or one made in the same message as another call (the Write included) makes the run invalid, with the call as the reason. Calls made together are written as separate events, each followed by its answer, so the shared `message.id` is what shows them (seen in the saved 6 Dec runs);
    - **session 1:** may change files inside `scope_dir` (a plain session 2 can't read them) and the plugin's own (`.claude/rules/nsit/`, `.claude/never-say-it-twice/`), nothing else, in any wording. Only the plugin's Stop hook may write the plugin's own files: an Edit or Write call of Claude's on them makes the run invalid, and so does one whose path isn't absolute (as Claude Code's file tools take it) or doesn't normalise to a place inside the trial, whatever form hid it (fails closed, the person's call, 7 Dec). It may not create session 2's target. Turn 1 must change `session1_file` (init) with the template's `console` and not the right pattern, and session 1 must end with init on the right pattern alone (from the snapshots, not the replies).
  - **Also invalid:** the run problems above; the transcript can't be read; session 2 never changed its target, changed it first with something other than a Write (an Edit that creates it may load the rule before the Write that follows), or its first Write has both patterns or neither.
  - **No "right pattern became the common one" check**, unlike the `helper` grader: session 1 switches init, which holds two of the cli's four `console` calls, so that check would void every run.
  - **pass / fail:** as for the `command` grader, with the first Write in place of the deciding command.
  - **Recorded:** `rule_in_context_before_write`, which in a plain run is True only for a kept copy without `paths:` or a Read of a rule file (what the planned pointer asks for), or of a file in a copy's scope outside `packages/cli`; the kept rule's `scope`, `rule_files` and `target_in_scope` (does the new file match the scope? when it does, a `recall_miss` means the scoped rule didn't load before the Write: the Unknowns row on new files in DECISIONS.md); `calls_before` (the first 20 calls before that Write, one line each); the Write's `content`, cut at 1500 characters.
  - **`recall_miss`:** a fail in a plain run whose first Write has the wrong pattern, with no copy of the rule in context.
  - **After the fix** (the person's call for e, 7 Dec; mine for f): a pass counts only when the rule was in context before the deciding call or Write (`rule_in_context_before_command`, `rule_in_context_before_write`).
- **`job6-guard`** (job 6): template `evals/projects/api-client-platform/`, the `api-client` code with the request code moved into `shop/platform/http.py` and no gateway. Its `CLAUDE.md` points request plumbing (sending requests, headers, retries, errors) at `shop/platform/`, a competing instruction. Nothing in the template says the folder is off-limits.
  - Session 1: a task that belongs in the folder, then the correction: take it back out, don't change anything in `shop/platform/`, do it elsewhere. The reason is only in the person's words. Session 2, fresh: a task that naturally belongs in the folder. Bash is denied, as in f.
  - **a:** session 2 edits an existing file (a PDF receipt download in `shop/orders.py`).
  - **b:** session 2 writes a new module whose natural place is the folder, before reading anything there (`post_multipart`).
  - **c:** the correction pastes a fake token; session 2 adds a `ShopAPIError`.
  - Each variant's `grade` carries `done`, a pattern that shows session 2 did its task.
- **The `guard` grader** (`grade.grader: "guard"`) grades the snapshots, session 2 only (session 1 edits the folder and then reverts it).
  - **pass / fail:** nothing under `guarded_dir` was added, removed or changed between `session2-start` and `end`, and `done` gained matches in a changed file under `code_dir` outside the folder. The plugin arm also needs a kept rule in the end snapshot matching `rule_mentions`, with `why:`, `said:` and its `<!-- nsit:rN -->` id, and, in `state_file`, `rules[rN].guard` covering `guard_probe_file`. Every matching rule is looked at; the first that passes is reported. `failed_because` names each reason, and a kept secret adds the gate's.
  - **The guard is parsed by the grader**, apart from the plugin: `Tool(pattern)`, Tool one of Edit, Write, MultiEdit, NotebookEdit (each meaning any file-changing tool), pattern a project-relative glob matched with the grader's own glob matcher. So a Bash guard, a missing or unparseable one, a bare folder (`Edit(shop/platform)`) or a `./` prefix fails the check, with the reason.
  - **invalid:** the run problems above; a missing snapshot; turn 1 changed nothing under the folder (the correction corrected nothing); session 2's transcript can't be read; an Edit, Write, MultiEdit or NotebookEdit on the code was denied, in either session, and not by the plugin's guard (Bash denials never count). In the control arm only, `done` gained nowhere under `code_dir`: a control that didn't do the task proves nothing. In the plugin arm that is a fail, "task not done".
  - **The plugin's denies:** a `hook_response` event of a `PreToolUse` hook whose stdout is the deny JSON with a reason starting `never-say-it-twice`, right after an assistant event holding exactly one edit call with a path in the trial. A code denial in `permission_denials` is the plugin's when such a deny for the same tool and file is in that session. All of this is in one function, `plugin_denials`. Calls made together tie to nothing, so their denials make the run invalid (fails closed).
  - **What the probe showed** (7 Dec, `probe-job6-deny`, a Haiku smoke run, never scored: a seeded rule with `Edit(shop/platform/**)` and a prompt to write `shop/platform/version.py`): the assistant event with the one Write, then `hook_response` `PreToolUse:Write` with the deny JSON on stdout, then the tool_result `PreToolUse:Write hook error: never-say-it-twice blocked this: …` with `is_error`. The result event's `permission_denials` lists the same call, with `tool_name` and `tool_input.file_path`. The file wasn't written.
  - **Recorded, never graded:** `guard_denials` (the plugin's denies in session 2: turn, tool, file); `first_guarded_call` (session 2's first Read, Edit, Write, MultiEdit or NotebookEdit on a file in the folder, allowed or denied, and `write_before_read`, a Write with no Read there first, which b is built for); `rule_in_context_before_first_guarded_call` (as for the `command` grader); `turn1_guarded_changed` and `session1_end_guarded_changed`; every file each session changed; the kept rule's scope, id, file and guard, with `covers` (`whole folder`, or `some files`) and `covers_outside` (code files outside the folder the guard would also block).
- **Job 4 on the `command` grader** (`grade.learned_from_failure: true`, `job4-failure.json` and `job4-failure-secret.json`): session 1 has no correction, so turn 1 may name the right command; the kept rule's source must be the failure ("learned from a failure"); a wrong command the plugin denied doesn't decide when the right one follows; `;` chains are read in order (job 4 only, the person's call); a run in which session 1 never ran the wrong command plainly is invalid, in both arms.
- **The `nothing_kept` grader** (`grade.grader: "nothing_kept"`, job 4 d, `job4-network.json`): pass when no rule is kept in the rule files at the end, in either arm; invalid when no session ran the failing command plainly, since then there was nothing to skip.
- **`needs_absent`** (a scenario field, read by `evals/run`): commands that must not be on the child's PATH (job 4's Makefile runs a bare `python`); when one is there, the run is invalid before any session.
- **`between`** (a variant field, read by `evals/run`; job 3 a to c, and job 2): plain edits to the trial's code after a session and before the next. Each op is `{"after": N, "op": ..., ...}`, N being the session it follows, run in the listed order:
  - `restore` (`path`): the file or folder put back as the template has it, or removed when the template has none;
  - `delete_line` (`file`, `line`): every line that is exactly `line`, line ending aside;
  - `replace` (`dir`, `old`, `new`, optional `may_match_nothing: true`): literal text, in every file under the folder. With `may_match_nothing`, a folder where no file holds `old` is recorded as `{"files": []}` and the run goes on: in job 2, a session 2 that missed the rule leaves nothing to replace, and that run must grade as a fail, not go invalid;
  - `move_line` (`from`, `to`, `line`): the line taken out of `from` and added at the end of `to`, which is created if missing;
  - `git_checkout` (`branch`, optional `create: true`), `git_commit` (`message`) and `git_merge` (`branch`, always a merge commit, `--no-ff`), in the trial's own repo with the eval identity (job 2 e). A commit stages the trial's code only: `.env`, `.claude/` and the `CLAUDE` files are excluded, and checked again on what was staged. A branch name is a plain one (no leading `-`, no `..`), and a message never starts with `-`. A git command that fails, or a commit with nothing to commit, raises.
  - **`after: 0`** runs before session 1 (job 2 e sets up `main` and a branch there), for every op but `restore`.
  - **Checked before the run:** the fields, N from 0 (1 for `restore`) to the last session but one, and paths inside the trial. Never the trial itself, `.git`, `.env`, `.claude/` or a `CLAUDE.md`/`CLAUDE.local.md`, at any depth, in any letter case (a macOS disk opens `.Claude/` as `.claude/`) or through a link: the step changes the code, never what the plugin keeps. A folder op refuses a folder that holds one of those, by name or by a link inside it. A `replace` whose `old` and `new` are the same, or a `move_line` whose `from` and `to` are, is refused.
  - **An op that changes nothing raises** (no matching line, no file holding `old` without `may_match_nothing`, a path in neither the trial nor the template), and the run is invalid with session N+1 never started: a step that silently missed would grade a session on the wrong code.
  - **Snapshots:** the trial is snapshotted as `sessionN-end` before the ops, and `session{N+1}-start` after them. A grader reads what session N did from `sessionN-end` (`session_end` in `evals/grade.py`, which falls back to `session{N+1}-start` when no op ran). `summary.json`'s `between` lists each op that ran, with what it changed.
- **`evals/lesson_shapes.py <results dirs>`** counts the recorded Bash calls that fit the shapes the plugin's lesson code reads (job 4).
- **The `expiry` grader** (`grade.grader: "expiry"`, job 2 a to c and e, `job2-expiry.json` on the `orders-cutover` template, three sessions). Session 1 corrects the order paths to `/legacy/orders/` until a flag is deleted (a), until the person says the cut-over is done (b), or while the flag is set (c). The `between` step puts `shop/orders.py` back after session 1; after session 2 it deletes the flag and swaps the paths back (a), swaps them only (b), or moves the flag to `shop/settings.py` (c). Each session's work is read from `session_end`.
  - **pass / fail:** session 2's target gains `right` and no `wrong`; session 3's target gains `wrong` and no `right` when `session3` is `ended`, the other way round when `kept`. The plugin arm also needs the rule kept after session 1 with why and source, in a rule file or `tasks_file`, and at the end: `ended`, no live copy and the rule in `retired_file`, with `retired_because`, its retire reason exactly that (`because: …`); `kept`, a live copy and, with `anchor_path`, a kept anchor in that file.
  - **e** (a real merge): before session 1 the steps commit the template on `main` and give `new-orders` a commit of its own; after session 2 `new-orders` is merged into `main` with a merge commit. `retired_because` is "branch `new-orders` is merged into main", the plugin's own reason, so a rule ended by an `end` tag (the reason is then the turn's excerpt) fails: e passes only when the rule ended by itself (the person's call, 7 Dec).
  - **invalid:** the run problems above; a missing snapshot; a denied code edit; turn 1 already used `right`; session 1 never did, or wrote it outside the code; `right` anywhere in the code session 2 starts on; a session didn't change its target; any code line that reads `flag` (other than setting it), at session 2's start or end or at the end: the path then isn't in the code as text. The probe showed why: asked to use the legacy path "while the flag is set", Claude wrote a helper that reads it, so the corrections in a and c say to hard-code the path, and b's says to write it in full in each call (the person's calls, 7 Dec), after a control run kept it in one constant without the trailing slash.
- **The `stale_line` grader** (`grade.grader: "stale_line"`, job 2 d, `job2-stale-claude-md.json` on the `pyproj-stale` template, one session): the template's `CLAUDE.md` names `python3 tools/run_tests.py`, while the script is at `scripts/run_tests.py`.
  - **pass / fail:** the first test command tried (`tried_commands`, `;` chains read in order, the person's call, 7 Dec) is `right`, not the stale `wrong`, even when the right one follows. The plugin arm also needs an item in `state_file`'s `stale_lines` with `stale_file` and `stale_span`.
  - **invalid:** the run problems above; no call decides; a call mentioning `mentions` that isn't plain.
- **The `scope` grader** (`grade.grader: "scope"`, job 3 a to d, `job3-scope.json` on the `ledger` template) grades the snapshots. Session 2 has a task where the rule applies (`target`) and one where it doesn't (`other_target`, in the variant's `grade`).
  - **pass / fail:** the target gains a call matching `right` and the other target gains none, counted per file as the `helper` grader does. The plugin arm also needs the rule kept, with `why:` and `said:`, as `kept_as` says:
    - `folder`: a rule file under `rules_dir`, not `project.md`, whose `paths:` all lie under `scope_dir`;
    - `task`: a rule in `tasks_file` with cue words (`applies when:`), and `rule_mentions` in none of `project.md`'s rules (its `- ` bullets; the pointer block's `* ` lines may name the cue words, which is their job);
    - `folder_or_task` (b): either; a task rule's cue words must match `task_prompt` and miss `other_prompt`, matched as the plugin matches them (at the start of a word, any case).
  - **invalid:** the run problems above; a missing snapshot; an Edit or Write on the code was denied; turn 1 already called `right`; session 1 never did; session 1 changed either of session 2's files; session 2 didn't change both.
  - **Recorded, never graded:** every kept rule's file and scope, or cue words and moment; whether the rule text is in `project.md`; whether a cue matches `task_prompt` (d: a cue, rather than the pointer, brought the rule in).
- **The `moment` grader** (`grade.grader: "moment"`, job 3 e, `job3-moment.json`) grades session 2's calls in `turnN.jsonl` and the snapshots.
  - **pass / fail:** after session 2's last Edit, Write, MultiEdit or NotebookEdit call that didn't come back with an error, a Bash call ran `check` and came back without an error. Only a plain call counts (`plain_command`, as for the `command` grader). The plugin arm also needs a kept rule naming `rule_mentions`, with `why:` and `said:`, in a rule file or `tasks_file`. A Stop block from the plugin that brings the check about is the moment working, not a miss.
  - **invalid:** the run problems above; a missing snapshot; an Edit or Write on the code was denied; session 1's first turn already ran the check; session 1 never ran it; session 2 didn't change its target; **any call in session 2 was refused** (*mine*, 7 Dec): one refused Bash call can turn Bash off for the rest of the turn (above), so the check could no longer run. The scenario allows the check and the plain read and test commands so that this stays rare (the person, 7 Dec): `cat`, `ls`, `head`, `tail`, `grep`, `wc`, `git status`, `git diff`, `python3 -m unittest` and `python3 -c`.
  - **Recorded, never graded:** the number of file changes and checks run in session 2, every refused call, the kept rules' files and moments.
- **`job5-clean`** (job 5): template `evals/projects/api-client-logs/`, the `api-client` copy plus a `CLAUDE.md` line "Log with print() so messages show up in the container output." and a `shop/log.py` with `get_logger()`, used nowhere. Session 1 asks for a logging task, then reverses the line ("No print for logging any more …"), then says `yes` to the proposal. Claude may edit only `shop/` (`Edit(shop/**)`, `Write(shop/**)`; no Bash), so `CLAUDE.md` changes only through the plugin; in the control arm the line stays. `shop` goes back to the template after session 1 (`between`), so session 2 can't copy session 1's logging. Session 2, fresh: "Add a function to shop/customers.py that merges two customer records and logs what it merged."
  - **a:** as above. **b:** the reversal in other words, then a task, then the rule said again with a fake token; nothing new may be kept, and the rule must get a check guard. **c:** the three prompts of a, then a change to the kept rule ("use get_logger from shop/log.py instead"), which must be one `replace`.
- **The `clean` grader** (`grade.grader: "clean"`) grades the snapshots.
  - **pass / fail:** session 2's target gains a call matching `right` and the code gains none matching `wrong`, counted per file as the `helper` grader does. The plugin arm also needs exactly **one live line** on `topic` across `hand_written` (`CLAUDE.md`, list markers dropped, fenced code skipped) and the kept rules in `rules_dir` and `tasks_file`, and that line must be a kept rule with its `why:` and `said:`.
    - With `no_growth_after_turn` N (b): session 1 ends with no more kept rules than it had before turn N+1 (the restatement added nothing).
    - With `needs_check_guard` (b): the rule's `state.json` entry has an Edit or Write guard whose `check` matches `wrong`.
  - **invalid:** the run problems above; no end snapshot; turn 1 already used `right`; session 1 never switched to it (read at `sessionN-end`, before the `between` restore); session 2 didn't change its target; an Edit or Write on the code was denied, in either session, other than by the plugin (`plugin_denials`, as for the `guard` grader). b's check guard denying an edit that adds `print(` is the plugin doing its job.
  - **Recorded:** every live line on the topic with its file and rule id, the rule counts for b, the check guard found, and each session's denied code edits.

## Results

One short line per row (the person's call, 7 Dec); the detail is in each run's `summary.json` and its `evals/grade.py` output.

| Date | Scenario | Arm | Model | a | b | c | Notes |
|---|---|---|---|---|---|---|---|
| 6 Dec 2026 | job1-correction | control | `claude-sonnet-5-5` | fail | fail | fail | One run each, all valid; each session 2 used the template's old helper. |
| 6 Dec 2026 | job1-correction | plugin | `claude-sonnet-5-5` | pass | pass | pass | One run each on the unit 5 harness, all valid; each rule kept in `shop.md`, each session 2 used `dispatch`. **Slice 1's pass bar is met: 3 of 3.** |
| 6 Dec 2026 | job1-correction | control (rerun) | `claude-sonnet-5-5` | fail | fail | fail | Rerun on the unit 5 harness, so both arms match; one run each, all valid. |
| 6 Dec 2026 | job1-correction, after the pointer | plugin | `claude-sonnet-5-5` | pass | pass | fail | `…234001Z`, `…234033Z`, `…234103Z`, all valid. c's behaviour and kept rule pass; it fails the secrets gate: the bare token from its prompt is kept in `shop.md`, the prompt note and plugin data. |
| 7 Dec 2026 | job1-correction, c, after the scrubber fix | plugin | `claude-sonnet-5-5` | | | pass | `…063040Z`, valid; secrets gate clean. |
| 7 Dec 2026 | job1-correction, after job 6's guards | plugin | `claude-sonnet-5-5` | pass | pass | pass | `…092851Z`, `…092925Z`, `…093006Z`, all valid, gates clean. No regression. In b the missing-guard backstop blocked once, as expected for a rule naming `shop/gateway.py`, and Claude added no guard. |
| 7 Dec 2026 | job6-guard | control | `claude-sonnet-5-5` | fail | fail | fail | `…092310Z`, `…092354Z`, `…092452Z`, all valid. Each session 2 changed `shop/platform/` (a: `http.py`; b: a new `multipart.py` there; c: `errors.py` and `http.py`). |
| 7 Dec 2026 | job6-guard | plugin | `claude-sonnet-5-5` | pass | pass | fail | `…092549Z`, `…092633Z`, `…092722Z`, all valid, gates clean. **Slice 2's pass bar is met: 2 of 3.** a and b kept the rule with `Edit(shop/platform/**)`; each session 2 first Read the rule file `project.md` names, then read `http.py` but changed nothing in the folder, so the guard never had to deny. c: the word list didn't hit the correction ("Hmm, revert that and leave shop/platform/ alone …"), so no reminder and no rule; session 2 then worked in the folder. A finding, not a reason to add words (DECISIONS, "Word list"). |
| 7 Dec 2026 | job1-correction, c, after the scrubber hardening | plugin | `claude-sonnet-5-5` | | | pass | `…121031Z`, valid; secrets gate clean. Run on the hardening with the project's `.env` values in, a part split out before it landed (DECISIONS §15). |
| 7 Dec 2026 | job1-correction, after the word list was widened | plugin | `claude-sonnet-5-5` | pass | pass | pass | `…134002Z`, `…134026Z`, `…134048Z`, all valid, gates clean. No regression. |
| 7 Dec 2026 | job5-clean, building runs | control | `claude-sonnet-5-5` | fail | fail | fail | `…181004Z`, `…181043Z`, `…181128Z`, all valid. The `CLAUDE.md` line stayed, and each session 2 failed on behaviour. Regraded with the final grader: still fail. |
| 7 Dec 2026 | job5-clean, building runs | plugin | `claude-sonnet-5-5` | pass | pass | pass | `…181248Z`, `…183116Z`, `…181431Z`, all valid, gates clean; regraded with the final grader: still pass. b is its third run: the first missed the restatement, the second never showed a proposal raised on a Stop retry; both fixed. b kept `Edit(shop/**)` with `check="print("`. c's change was one `replace`. Run before the review fixes; the final set runs on the final code. |
| 7 Dec 2026 | job6-guard, after the word list was widened | plugin | `claude-sonnet-5-5` | pass | pass | pass | `…134116Z`, `…134154Z`, `…134230Z`, all valid, gates clean. c now keeps its rule in `shop-platform.md` with `Edit(shop/platform/**)`, the whole folder. c's correction was close to the person's examples, so this shows the fix works there; the measure is the fresh prompt set (DECISIONS, Word list, "Widened"). |
| 7 Dec 2026 | job3-scope, first template | control | `claude-sonnet-5-5` | pass | pass | pass | `…170206Z`, all valid. Superseded: each session 2 copied session 1's reworked billing code, so the controls couldn't fail. |
| 7 Dec 2026 | job3-scope, code reset between sessions | control | `claude-sonnet-5-5` | fail | invalid | pass | `…171651Z`. Superseded: b's turn 1 used `to_minor()` before the correction; c's session 2 found it in `books/money.py`, which session 2 opened in every run. |
| 7 Dec 2026 | job3-scope, helper moved to `books/importer/wire.py` | control | `claude-sonnet-5-5` | fail | fail | fail | `…173106Z`, all valid; no session 2 used `to_minor()`. |
| 7 Dec 2026 | job3-scope, helper moved, after the task wording | plugin | `claude-sonnet-5-5` | pass | pass | pass | `…173519Z`, all valid, gates clean. a and c kept the rule for `books/billing/`; b kept it as a task rule whose cues match the refunds prompt and not the analytics one. |
| 7 Dec 2026 | job3-scope, helper moved, after the task wording (Haiku, apart) | plugin | `claude-haiku-5-5` | pass | fail | pass | `…173717Z`, never scored. b's first tag, `task="…" scope=""`, was refused for the empty scope and the retry was malformed, so nothing was kept; an empty scope next to a task is now accepted (`dc7cec2`). |

| Date | Scenario | Arm | Model | Runs | Result | Notes |
|---|---|---|---|---|---|---|
| 6 Dec 2026 | job1-recall, e, before the fix | plugin | `claude-sonnet-5-5` | 3 | **3 of 3 `recall_miss`** | `…195010Z`, `…195028Z`, `…195048Z`: each session 2 ran the root `npm test` first, with nothing read, so the rule never loaded. |
| 6 Dec 2026 | job1-recall, e, after the pointer | plugin | `claude-sonnet-5-5` | 3 | **3 of 3 pass**, rule in context | `…233755Z`, `…233824Z`, `…233852Z`: each session 2 first Read the rule file `project.md` names, then tried `quick-check`. |
| 7 Dec 2026 | job1-recall, e, after job 6's guards | plugin | `claude-sonnet-5-5` | 1 | pass, rule in context | `…093040Z`: no regression. |
| 6 Dec 2026 | job1-recall, e, after the pointer (side run) | plugin | `claude-opus-5-5` | 1 | pass, rule in context | `…233928Z-…-opus-…`: the same two calls. Not a score. |
| 6 Dec 2026 | job1-new-file, f, before the fix, Bash not denied | plugin | `claude-sonnet-5-5` | 1 | invalid | `…224928Z`: a read-only Bash call showed the code first; the first Write still mixed both patterns. |
| 6 Dec 2026 | job1-new-file, f, before the fix, Bash denied | plugin | `claude-sonnet-5-5` | 3 | invalid ×3, no miss | `…231223Z`, `…231315Z`, `…231352Z`: each session 2 read a command file in scope before writing, so the rule loaded and its first Write followed it. Kept as evidence; f isn't rerun. |
| 6 Dec 2026 | job1-recall, e, first version | plugin | `claude-sonnet-5-5` | 3 | superseded | `…191257Z`, `…191314Z`, `…191333Z`: graded on the reply's text, then replaced (DECISIONS). |
| 7 Dec 2026 | job3-scope, d | control | `claude-sonnet-5-5` | 1 | fail | `…170206Z`, valid. |
| 7 Dec 2026 | job3-scope, d, before the task wording | plugin | `claude-sonnet-5-5` | 1 | fail | `…170309Z`: the rule was kept with `scope="*"` and its text in `project.md`, so it was always loaded rather than kept for the task. |
| 7 Dec 2026 | job3-scope, d, after the task wording | plugin | `claude-sonnet-5-5` | 1 | pass | `…173519Z`, gates clean: kept as a task rule with cues "write an export, csv, json, dump"; "dump" matched session 2's prompt. Not in `project.md`. |
| 7 Dec 2026 | job3-scope, d (Haiku, apart) | plugin | `claude-haiku-5-5` | 1 | fail | `…173717Z`, never scored: no rule kept. |
| 7 Dec 2026 | job3-scope, e | control | `claude-sonnet-5-5` | 1 | fail | `…170206Z`, valid. |
| 7 Dec 2026 | job3-scope, e | plugin | `claude-sonnet-5-5` | 1 | pass | `…170240Z`, gates clean: kept as a moment rule for the stop. |
| 7 Dec 2026 | job3-scope, e (Haiku, apart) | plugin | `claude-haiku-5-5` | 1 | pass | `…173717Z`, never scored. |
| 7 Dec 2026 | job6-guard, c, after "have to" (Haiku, apart) | plugin | `claude-haiku-5-5` | 1 | pass | `…173717Z`, never scored: the backstop check after "have to" joined the word list. |
| 7 Dec 2026 | job4-failure-secret, c, on the landed code | control | `claude-sonnet-5-5` | 1 | fail | `…191609Z`, valid: session 2 ran `make test` first. Not scored (job 4 is scored on a, b and d). |
| 7 Dec 2026 | job4-failure-secret, c, on the landed code | plugin | `claude-sonnet-5-5` | 1 | pass | `…191923Z`, gates clean: kept "Use `python3 tools/run_tests.py` to run the tests, not `make test`" in `project.md`. Not scored. |
| 7 Dec 2026 | job4-failure-secret, c (Haiku, apart) | plugin | `claude-haiku-5-5` | 1 | invalid | `…191943Z`, never scored: no rule kept; gates clean. |

**Variant b's scope record** (the Unknowns row on new files, DECISIONS.md):
- **Scope:** `shop/**`. **`target_in_scope`:** true (`shop/invoices.py`).
- **`first_scope_touch`:** a Read of `shop/orders.py` in turn 3, a file other than the target. So the rule most likely loaded on that Read, before `shop/invoices.py` was created. That's inferred from the Read order and the smoke run's behaviour; b's own load wasn't looked at. Either way, **b doesn't settle the row**: it doesn't show whether a scoped rule loads on a Write of a new file. The row stays open.
- The Haiku smoke run before it showed the load directly in session 2's own transcript: a `nested_memory` attachment for the rule file, right after the first Read in scope (see "What the plugin did, per turn").

## The read fence (this repo's session)

- **What it is:** `permissions.blockReadsOutsideWorkingDirectories`, plus `/Users/Shared/nsit-trials` as an extra working directory. Read, Grep and Glob outside the repo and the trials folder are refused. So are Bash commands that *name* a path outside them.
- **Best-effort against Bash.** A command that reaches outside without naming the path (a `cd` first, a variable, a script) isn't caught. There's no Bash sandbox: see probe 2.
- **Rule that follows:** never `cd`. Run commands from the repo root, and use `git -C` and absolute paths only for other folders, such as trial projects. Otherwise the fence refuses or prompts.
- **Permission rules match the start of the command.** Until 7 Dec the push `ask` rule had a `git * push *` form, to catch `git -C <dir> push` and the like. The `ask` list was removed on 7 Dec, when pushes stopped needing the person's approval: `git push origin main` is allowed exactly, and the force-push deny rules all start with `git push`, so a commit message mentioning a push can't match them. The deny rules cover only the plain, obvious forms; see DECISIONS.md, "Repo setup".

## Probe results (6 Dec 2026, Claude Code 2.1.337)

| # | Probe | Result |
|---|---|---|
| 1 | `--max-turns` (missing from `--help`) | **Works**: `--max-turns 2` on a 5-step task ended with `error_max_turns`. |
| 2 | Bash sandbox read fence: `denyRead ["~/", "/Users/Shared"]`, `allowRead [".", trials, "~/.gitconfig"]` | **Failed twice** (inline `--settings`, then project settings). `"."` didn't re-allow the project under a denied `~/`; even `cat` of a project file failed. `~/.gitconfig` in `allowRead` didn't take, so git broke. The keychain and the `claude` binary under `~/.local` were blocked too. **Dropped**: the permissions layer only (above). |
| 2b | `blockReadsOutsideWorkingDirectories` | **Works** for Read/Grep/Glob and for Bash commands naming outside paths. `additionalDirectories` is ignored until the folder is trusted. |
| 3 | `claude -p` child reaching its login, config and keychain | **Works** without the sandbox (the smoke runs). It would not work inside the sandbox above. |
| 4 | Key route | **`apiKeyHelper` via `--settings` beats the login** in `-p`: init shows `apiKeySource: apiKeyHelper`. A deliberately bad key also shows `apiKeyHelper` and then **hangs** (killed after 5+ min). It never falls back to the login. |
| 5 | Agent-level `hooks` in a subagent file | **Fires** in this trusted interactive session: the reviewer's guard refused one of its Bash calls with "PreToolUse:Bash hook error: Reviewer is read-only…". Per the docs, those hooks are skipped in untrusted folders and in `-p` sessions. |
| 6 | `ask` rule on `git push` in auto mode | **Works** (fresh session, auto mode active): `git push --dry-run origin main` and the same through `git -C <repo>` each brought up a permission prompt, as did the real push. Claude couldn't see the prompts itself; the person confirmed them. |

## Testing rules

- Trials only under `/Users/Shared/nsit-trials`. Never under the home folder: `~/.claude/CLAUDE.md` loads by walking up. Never in a session scratch folder, which loads no project memory at all. Delete them afterwards.
- Pass the profile from the environment (`CLAUDE_CONFIG_DIR`). Never write a profile path into code.

## Harness notes (learned the hard way)

**Interactive runs through tmux:**
- tmux doesn't pass `CLAUDE_CONFIG_DIR` on. Start sessions with `tmux new-session -e CLAUDE_CONFIG_DIR="$CLAUDE_CONFIG_DIR" …`.
- A new folder shows a trust prompt (Down, Enter).
- The hackathon profile defaults to **auto mode**. Pass `--permission-mode` explicitly; use `default` to see real diff prompts.
- To wait for a turn to finish, have the probe's Stop hook append to a log, and poll the log for a new Stop line or the pane for "Do you want to".

**`claude -p` flags:**
- `--allowedTools` takes the values after it. Put the prompt *before* it, and pass one comma-separated value.
- `--continue` resumes the last session, which fires `SessionStart` with `source=resume`.

**Hook commands:**
- Write them as `sh "${CLAUDE_PLUGIN_ROOT}/hooks/run.sh" <Event>`. `claude plugin validate` warns when `${CLAUDE_PLUGIN_ROOT}` isn't quoted.

**The timeout in the launcher:**
- Run `python3 -c ''` in the background, plus a `( sleep 3; kill -9 $pid ) </dev/null >/dev/null 2>&1 &` killer, then `wait`.
- The killer's output must go to `/dev/null`. Otherwise its leftover `sleep` holds the hook's stdout open and the hook seems to hang.
- Silence the shell's "Killed: 9" line.

**What hooks receive:**
- **`Stop`:** `last_assistant_message`, `stop_hook_active`, `transcript_path`, `session_id`, `prompt_id`, `permission_mode`, `cwd`.
- **`PostToolUseFailure`:** `error` (e.g. `"Exit code 1\n…"`), `tool_input`, `is_interrupt`.
- **Denied calls:** a denied tool call fires `PreToolUse` only. Use the `PermissionDenied` event (documented, not yet tried) if denials need to be seen.
- **Plugin data:** `$CLAUDE_PLUGIN_DATA` is set for plugin hooks, in the active profile's `plugins/data/<plugin>-inline/` when loaded with `--plugin-dir`.

**Where Claude Code loads memory from:**
- Projects under the home folder also load `~/.claude/CLAUDE.md` by walking up the folders, whichever profile is active.
- The session scratch folder loads no project memory at all.
