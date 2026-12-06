# Evals and test harness

How the plugin is tried end to end, and what we learned running Claude Code from scripts. The design is in [DECISIONS.md](../DECISIONS.md); the working rules are in [CLAUDE.md](../CLAUDE.md).

## Running

```sh
evals/run --prompt "first turn" [--prompt "next turn" ...] [--project TEMPLATE_DIR] \
          --max-turns N --max-budget-usd X --permission-mode MODE [--smoke] [--timeout S]
```

- **Isolation.** Every run is a throwaway project under `/Users/Shared/nsit-trials/<run-id>/`, never inside this repo. A child started inside the repo loads our `CLAUDE.md` and writes to our work log; that happened once. Each turn is a `claude -p` through `./try-plugin`, so only the plugin is loaded. Later turns use `--continue`.
- **Model.**
  - `claude-sonnet-5-5` for every scenario run, from baseline to the final round, or the numbers don't compare.
  - `--smoke` switches to `claude-haiku-5-5`. It's for harness checks, and for the separate Haiku pass before hand-in, which never counts toward the scores. Smoke results are tagged `"kind": "smoke"`, so they stay out of every comparison.
  - The model is a constant in `evals/run`, and a unit test pins it.
- **Limits.** `--max-turns` (at least 1), `--max-budget-usd` (finite, at least 0.01) and `--permission-mode` are required; the runner refuses to start without them. They apply **per turn**, so 3 prompts can spend 3 × the budget. `--timeout` (default 600 s per turn) is a wall-clock cap: a child with a bad key hangs instead of failing. On a timeout the whole process group is killed.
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
  - resumed the first turn's session;
  - ended with a successful result.

  The runner stops at the first bad turn.
- **Results.** Results go to `evals/results/<run-id>/` (gitignored): one `turnN.jsonl` per turn and a `summary.json` with the requested and observed model, key source, session, cost, turns and the first problem. Key-shaped strings are redacted on write. The summary is written even if the runner crashes.
- **Leak scan.** This pipes the key into `grep` and lists only file names, so the key is never printed: `security find-generic-password -s nsit-evals -w | grep -rlFf - evals/results /Users/Shared/nsit-trials "$CLAUDE_CONFIG_DIR/projects"`. No output means clean.
- **Clean-up.** Delete trial folders when done.

## The read fence (this repo's session)

- **What it is:** `permissions.blockReadsOutsideWorkingDirectories`, plus `/Users/Shared/nsit-trials` as an extra working directory. Read, Grep and Glob outside the repo and the trials folder are refused. So are Bash commands that *name* a path outside them.
- **Best-effort against Bash.** A command that reaches outside without naming the path (a `cd` first, a variable, a script) isn't caught. There's no Bash sandbox: see probe 2.
- **Rule that follows:** never `cd`. Run commands from the repo root, and use `git -C` and absolute paths only for other folders, such as trial projects. Otherwise the fence refuses or prompts.
- **Permission rules match the start of the command.** So the push `ask` rule also has a `git * push *` form, which catches `git -C <dir> push`, `git --no-pager push` and the like. A false match, such as a message containing "push", only costs a prompt. The deny rules cover only the plain, obvious forms; see DECISIONS.md, "Repo setup".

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
