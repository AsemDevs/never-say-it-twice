# never-say-it-twice

A Claude Code plugin that turns your corrections into project rules, each with why, your words and the date. Later sessions load a rule where it applies, end it when it no longer holds, and can block the next attempt to break it.

## Install

You need macOS or Linux, `python3` 3.8 or later (standard library only), and Claude Code. Without a working `python3` 3.8 the plugin steps aside: every hook exits 0, nothing is kept, and the session start shows one line saying why.

```
/plugin install never-say-it-twice --marketplace AsemDevs/never-say-it-twice
```

Or add the marketplace with `/plugin marketplace add AsemDevs/never-say-it-twice`, then `/plugin install never-say-it-twice@never-say-it-twice`. Start a new session afterwards. To try it on a project without your own Claude setup, clone this repo and run `./try-plugin ~/some-project`.

## Example

You correct Claude in passing:

> No, not get_json. API calls here go through gateway.dispatch, because the http helpers hit the backend directly and skip the gateway's rate limiting. Switch that function over please.

The plugin keeps this in `.claude/rules/nsit/shop.md`, and the next session loads it whenever Claude works on a file under `shop/` (this is the file from one of the final eval runs; "nsit eval" is the trial project's git user name):

```markdown
---
paths:
  - "shop/**"
---
# shop
Applies when working on files matching `shop/**`. Kept by never-say-it-twice.

- Send API calls through gateway.dispatch, not the shop/http.py helpers (get_json, post_json, etc.).
  why: the http helpers hit the backend directly and skip the gateway's rate limiting · said: "No, not get_json. API calls here go through gateway.dispatch, because the http helpers hit the backend directly and skip the gateway's rate limiting. Switch that function over please." (nsit eval, 2026-12-08)
  <!-- nsit:r1 -->
```

## The six jobs

| Job | What it does |
|---|---|
| 1. Remember what was agreed, and why | A correction becomes a rule with why, source and scope, and loads in later sessions where it applies. |
| 2. Know when a rule stops applying | A rule can last until a date, a branch merge, a path, something you say, or while some code is there, and one whose end the plugin can check is retired at session start once that end has come. Stale lines in your own `CLAUDE.md` are named. |
| 3. Apply a rule only where it belongs | A rule goes to a file scoped by path, so it loads only for matching files, and a rule for a kind of work comes in when a prompt names that work. |
| 4. Learn from what went wrong | When a command fails and a different one then does the job, in the same turn or the next, Claude can keep the pair, and the failing command is blocked next time. |
| 5. Keep the instructions clean | A repeated rule is refused, a kept rule is changed with `replace`, the store has size caps, and a rule that reverses a line of your `CLAUDE.md` proposes removing it, applied only on your yes. |
| 6. Stop a rule being broken again | A rule with a guard blocks the first action that breaks it, and a plain shell write into a guarded folder is refused too; one the plugin can't read is told to Claude right after it runs. |

How each job works, step by step, is in [docs/how-it-works.md](docs/how-it-works.md).

## Extensions

Five things the plugin does beyond keeping a rule. The tests are in `tests/`.

| Feature | What you see happen | Test |
|---|---|---|
| A rule backed by a check | When you say a kept rule again, Claude can give it a check such as `check="print("` on `shop/**`, and then only an edit there that adds `print(` is blocked. | `test_plugin_clean_hooks.py` |
| A failing command turned into an instruction | When a command fails and a different one then works, in the same turn or the next, Claude can keep the pair, and the failing command is then blocked with a pointer to the one that worked. | `test_plugin_lessons.py`, `test_plugin_next_turn_lesson.py` |
| A rule follows moved code | A rule tied to a piece of code follows it to its new file, and ends at the next session start once that code is gone. | `test_plugin_ending.py`, `test_plugin_scope_move.py` |
| A one-time pass, logged | Typing `nsit allow r3` on its own line lets one blocked use of rule r3 through in that session, and the plugin logs it. | `test_plugin_guards.py` |
| All kept rules at a glance | Typing `/nsit-rules` shows every kept rule in one table, with why, who said it, when, where it applies, when it ends and what it blocks. | `test_plugin_rules_view.py` |

Two of these follow ideas from the brief: a rule backed by a check, and a failing command turned into an instruction.

## What it writes, and where

| Path | What |
|---|---|
| `.claude/rules/nsit/project.md` | Rules for the whole project, and a list of the scoped rule files; loads at every launch. |
| `.claude/rules/nsit/<area>.md` | Rules for some files, with `paths:` frontmatter; loads when Claude reads or edits a matching file. |
| `.claude/never-say-it-twice/tasks.md` | Rules for a kind of work or a moment; a prompt naming the work, or the moment, brings one in. |
| `.claude/never-say-it-twice/retired.md` | Rules that ended, with when and why; nothing here is loaded or enforced. |
| `.claude/never-say-it-twice/state.json` | Machine fields for each rule (guard, end, anchor, cue words), one-use grants and pending proposals; the `.md` files win any conflict. If it can't be read, it is moved aside and rebuilt from the rule files, and what only it held is lost, logged and told at the next session start. |
| `.claude/never-say-it-twice/log.md`, `.lock` | Each `nsit allow` grant and its use; an empty lock file. |
| Plugin data folder (`$CLAUDE_PLUGIN_DATA`) | Per-session notes (a scrubbed excerpt of your prompt, failed commands, files changed) and `nsit.log`, outside the project. |

The project files are plain text, meant to be read and committed. The plugin never writes your code, or anything outside the project and its data folder but one temp file for the python3 check, and changes your `CLAUDE.md` only for a line you accepted a proposal for. Claude hands rules over in a tag at the end of its reply and only the hook scripts write, so it works in the strictest permission mode (`dontAsk`) too. Every file, in full, is listed in [docs/how-it-works.md](docs/how-it-works.md#what-it-writes-in-full).

## Secrets

Every text the plugin keeps goes through one scrubber first, which replaces known key shapes, passwords in URLs, tokens, values after secret-sounding names and long random-looking strings with `[redacted]`, and drops the values in your project's `.env` files that sit under secret-looking names or look random, wherever they show up. When your words mention a password, token, key or secret, a rule's source keeps only who and when, never the words.

It is a pattern scrubber, so it can miss a secret and errs on the safe side; what it covers, and its measured gaps, are in [DECISIONS.md §15](DECISIONS.md).

## Network and model calls

None: the hooks only read and write local files and run local, read-only `git`, and what is worth keeping is decided by the Claude session you are already running. That adds a little context, and sometimes one short extra turn.

**What it costs:** in a cost run on a real project, the plugin added about 460 input tokens to each model call, about 900 for a two-call message, even before any rule exists; a kept rule's tag is about 60 output tokens; and one short extra turn comes only when the plugin asks for something.

## Known limits

- **Claude decides what to keep.** A correction is kept only if Claude reads it as one (in real sessions on a scratch copy, 22 of 30 corrections were kept and 0 of 12 plain requests), and a reply with no tag gets no second ask, except to guard a rule you said again or after a command that didn't run and a different one worked.
- **Guards catch slips, not intent.** A shell write into a guarded folder that the check before the call can't read (a script, `sh -c`, a path in a variable) is told only after it runs, a command sent to the background is compared only when it starts, and `sh -c` or a subshell gets past a command guard.
- **The scrubber can miss a secret, and it can cut code.** A secret said in plain words ("the staging password is hunter2") isn't cut, though your words aren't quoted when they mention a password, token, key, secret or credentials (the session note still keeps short unsalted digests of them, and a rule's text can hold the value if Claude writes it there), and code after a name holding auth or session is cut, such as `session: AsyncSession` (the full list is in DECISIONS §15).
- **The duplicate check reads words, not meaning,** so a different rule that shares a kept rule's words can read as the same and isn't kept. Claude is told it kept nothing new, or asked to guard the kept rule if you said it again.
- **A smaller model can scope rules too narrow or too wide.** Haiku often keeps a rule for the one file it edited (the plugin keeps it for that file's folder instead when your words never named the file, which only partly helps) or uses a task rule on unrelated work; the runs are in "How it was tested".
- **Squash and rebase merges aren't seen as merges.** The rule stays while the branch exists, and you're asked about it once the branch is deleted.

## How it was tested

- **Unit tests:** `./test` runs them, with lint and format checks.
- **Evals:** scripted sessions on small template projects, where session 1 holds the correction and a fresh session 2 has to act on it, graded with no model call. The rules, scenarios, control runs and every result are in [evals/README.md](evals/README.md).
- **The final set,** on `6f7dbd6`: 3 Sonnet plugin runs per variant, and a variant passes when 2 of its first 3 valid runs pass; every scored variant passes, and every scored variant but the three below passed every run. Job 4 failure a and b passed 2 of 3 (in each fail the failed command ran again in the same call as the working one, so no lesson was kept), and job 3 scope c passed 7 of 12 over extra runs (each fail wrote no tag; on `6e73aa8`, before the reminder went out on every message, it passed 11 of 12, which points at that change but isn't proven).
- **Haiku, not scored:** a smoke run per variant, and two follow-ups. With one-file rules kept for their folder, job 2 expiry passed 6 of 8 runs against 0 of 4 before; on job 3 scope b, Haiku used a task rule on an analytics task in both runs that kept it.

## Video

*Link to come.*

## Repo layout

```
solution/           the plugin: hooks/hooks.json, the sh launcher, the Python package hooks/nsit/, and skills/nsit-rules/
.claude-plugin/     the marketplace entry, pointing at solution/
docs/               how it works, in detail
tests/              unit tests (./test)
evals/              the eval runner, graders, scenarios and template projects
DECISIONS.md        every design decision, with who made it and why
.worklog/           the build's work log, one entry per reply
memory/             the build's own notes: short pointers for a fresh session, not part of the plugin
try-plugin          runs Claude in another project with only this plugin loaded
check               the hackathon's pre-hand-in check
```

`./check` warns that some work-log entries hold a personal path or an email: a shared trials folder (`/Users/Shared/…`), a made-up `/home/u/proj` path and the reserved `eval@example.invalid` address. They stay, because the work log only ever gains new entries.

## Licence

MIT, see [LICENSE](LICENSE); `solution/LICENSE` is the same file, so an installed copy of the plugin carries it. The scrubber adapts key shapes from gitleaks (MIT); see [solution/THIRD_PARTY_NOTICES](solution/THIRD_PARTY_NOTICES).
