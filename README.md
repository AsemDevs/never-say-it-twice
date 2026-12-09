# never-say-it-twice

**Video:** [watch the 3 minute demo](https://youtu.be/jIhZ9vCRd3c), one take on a real site with Sonnet.

- **You correct Claude once:** "No, not get_json. API calls here go through gateway.dispatch, because the http helpers hit the backend directly and skip the gateway's rate limiting."
- **Without the plugin,** a fresh session goes back to the http helpers.
- **With it,** the correction is kept as a rule for `shop/`, and the next session calls `gateway.dispatch`.

**Result:** every test in the final set on `6f7dbd6` passes with the plugin; without it, Claude repeats the mistake. Details and exceptions: [evals/README.md](evals/README.md#results).

A Claude Code plugin that turns your corrections into project rules, each with why, your words and the date. Later sessions load a rule where it applies, end it when it no longer holds, and can block the next attempt to break it.

## Install

You need macOS or Linux, `python3` 3.8 or later (standard library only), `git`, and Claude Code 2.1.288 or later: before it, the changelog says, a scoped rule file loaded only when Claude read a matching file, not when it wrote or edited one. Without a working `python3` 3.8 the plugin steps aside: every hook exits 0, nothing is kept, and the session start shows one line saying why. Without `git` it still keeps and loads rules, but a rule's source says "you" instead of your git user name, a rule that ends on a branch is never ended by itself, only top-level build folders are skipped when looking for a rule's code, a moved file your `CLAUDE.md` names is found only if it kept its name, and a missing file it names that git would ignore can be called stale.

```
/plugin install never-say-it-twice --marketplace AsemDevs/never-say-it-twice
```

Or add the marketplace with `/plugin marketplace add AsemDevs/never-say-it-twice`, then `/plugin install never-say-it-twice@never-say-it-twice`. Start a new session afterwards. To try it on a project without your own Claude setup, clone this repo and run `./try-plugin ~/some-project`.

## Example

The correction above is kept in `.claude/rules/nsit/shop.md`, and the next session loads it whenever Claude works on a file under `shop/` (an example of what it keeps; "nsit eval" stands for your git user name):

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
| 1. Remember what was agreed, and why | A correction becomes a rule with why, source and scope, loaded in later sessions where it applies. |
| 2. Know when a rule stops applying | A rule can end on a date, a branch merge, a path, your word or its code going away, and stale lines in your `CLAUDE.md` are named. |
| 3. Apply a rule only where it belongs | A rule loads only for its files, or when a prompt names its kind of work. |
| 4. Learn from what went wrong | A failed command, then a different one that works in the same turn or the next, can become a rule that blocks the failed one. |
| 5. Keep the instructions clean | A repeated rule is refused, the store has size caps, and a rule that reverses a `CLAUDE.md` line proposes removing it, on your yes. |
| 6. Stop a rule being broken again | A rule with a guard blocks the first action that breaks it, and most plain shell writes into a guarded folder; guards catch slips, not intent, and their gaps are in DECISIONS ("Slice 2: job 6", "Guards", and "Known limits kept here, not in the README"). |

How each job works, step by step, is in [docs/how-it-works.md](docs/how-it-works.md).

## Extensions

Five things the plugin does beyond keeping a rule. The tests are in `tests/`.

| Feature | What you see happen | Test |
|---|---|---|
| A rule backed by a check | A rule you say again can get a check such as `check="print("`, so only an edit that adds `print(` is blocked. | `test_plugin_clean_hooks.py` |
| A failing command turned into an instruction | The failing command is blocked with a pointer to the one that worked. | `test_plugin_lessons.py`, `test_plugin_next_turn_lesson.py` |
| A rule follows moved code | A rule tied to code follows it to a new file, and ends once the code is gone. | `test_plugin_ending.py`, `test_plugin_scope_move.py` |
| A one-time pass, logged | `nsit allow r3` on its own line lets one blocked use of rule r3 through, and the plugin logs it. | `test_plugin_guards.py` |
| All kept rules at a glance | `/nsit-rules` shows every kept rule in one table. | `test_plugin_rules_view.py` |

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

Every text the plugin keeps goes through one scrubber first, which replaces known key shapes, passwords in URLs, tokens, values after secret-sounding names and long random-looking strings with `[redacted]`, and drops every value in your project's `.env` files, whatever its name, wherever it shows up. Only values too short or common to be a secret stay: under 4 characters, a number of up to 5 digits, a yes/no word and, only under a name that doesn't look secret, a loopback URL or a common setting such as `production` or `mysql`. When your words mention a password, token, key or secret, a rule's source keeps only who and when, never the words.

It is a pattern scrubber, so it can miss a secret and errs on the safe side; what it covers, and its measured gaps, are in [DECISIONS.md §15](DECISIONS.md).

## Network and model calls

None: the hooks only read and write local files and run local, read-only `git`, and what is worth keeping is decided by the Claude session you are already running. That adds a little context, and sometimes one short extra turn.

**What it costs:** in a cost run on a real project, the plugin added about 460 input tokens to each model call, about 900 for a two-call message, even before any rule exists; a kept rule's tag is about 60 output tokens; and one short extra turn comes only when the plugin asks for something.

## Known limits

- **Claude decides what to keep,** so a correction it doesn't read as one isn't kept (in real sessions on a scratch copy, 22 of 30 corrections were kept and 0 of 12 plain requests).
- **The scrubber can miss a secret and can cut code:** a password said in plain words isn't cut, so a rule's text can hold it if Claude writes it there and the session note keeps short unsalted digests of it, and code such as `session: AsyncSession` loses text (the full list is in DECISIONS §15).
- **The duplicate check reads words, not meaning,** so a different rule that shares a kept rule's words can be refused as a repeat.
- **A smaller model can scope rules too narrow or too wide:** Haiku often keeps a rule for the one file it edited, or uses a task rule on unrelated work (the runs are in "How it was tested").
- **Squash and rebase merges aren't seen as merges,** so the rule stays while the branch exists and is asked about once the branch is deleted.
- **The Stop hook can ask when it needn't, or not ask:** a plain question or a request with "every time" in it can get one extra Stop hook turn, and a rule said in another language can be kept without a block.
- **A working command chained with another in one call may not pair with the failure,** so no lesson is kept from it.
- **A proposal to change a `CLAUDE.md` line can be stale** if Claude edits that line itself before you answer.

## How it was tested

- **Unit tests:** `./test` runs them, with lint and format checks; it needs `ruff` at the version `ruff.toml` pins (`required-version`).
- **Evals:** scripted sessions on small template projects, where session 1 holds the correction and a fresh session 2 has to act on it, graded with no model call. The rules, scenarios, control runs and every result are in [evals/README.md](evals/README.md).
- **The final set,** on `6f7dbd6`: 3 Sonnet plugin runs per variant, and a variant passes when 2 of its first 3 valid runs pass; every scored variant passes, and every scored variant but the three below passed every run. Job 4 failure a and b passed 2 of 3 (in each fail the failed command ran again in the same call as the working one, so no lesson was kept), and job 3 scope c passed 7 of 12 over extra runs (each fail wrote no tag; on `6e73aa8`, before the reminder went out on every message, it passed 11 of 12, which points at that change but isn't proven).
- **The final set, rerun** on `ce6fece` after job 4's next-turn lessons: the same 81 Sonnet runs, all valid; 21 of 23 scored variants passed. Job 3 scope c failed its first 2 runs, though it passed 9 of 12 over all (each fail wrote no tag, so no rule was kept), and job 4 failure a passed 1 of 3: a failed command rerun at the start of the call that held the working one settled the failure. With job 4's fix for that, failure a and b each passed 3 of 3, so 22 of 23 pass. The runs are in [evals/README.md](evals/README.md#results). The final set ran on `6f7dbd6` and again on `ce6fece`, with job 4's fixes for failure a and b. With the Stop ask after a correction that changed files, job 3 scope c passed 6 of 6 and every other scored variant passed its one run, so 23 of 23 pass on that run; other changes after `ce6fece` are unit tested.
- **Haiku, not scored:** a smoke run per variant, and two follow-ups. With one-file rules kept for their folder, job 2 expiry passed 6 of 8 runs against 0 of 4 before; on job 3 scope b, Haiku used a task rule on an analytics task in both runs that kept it.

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

## Licence

MIT, see [LICENSE](LICENSE); `solution/LICENSE` is the same file, so an installed copy of the plugin carries it. The scrubber adapts key shapes from gitleaks (MIT); see [solution/THIRD_PARTY_NOTICES](solution/THIRD_PARTY_NOTICES).
