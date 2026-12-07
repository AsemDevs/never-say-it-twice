# never-say-it-twice

A Claude Code plugin that gives Claude a project memory. When you correct Claude in passing ("no, use `dispatch` for API calls, the old helpers skip the auth refresh"), it keeps that as a rule, with why, your words and the date, scoped to the files it's about. The next session has it loaded where it applies. When you say a command must not be run or a folder must be left alone, it blocks the next attempt instead of repeating the reminder.

It's built entirely from hooks. It calls no model and makes no network calls (see [Network and model calls](#network-and-model-calls)).

> **Status: work in progress.** Two of the challenge's six jobs are built and measured (1 and 6). The other four are designed in [DECISIONS.md](DECISIONS.md) but not built yet. The table below says which is which.

## The six jobs

| Job | Status | What it does today |
|---|---|---|
| 1. Remember what was agreed, and why | **Built** | A correction becomes a rule with why, source and scope, and loads in later sessions where it applies. |
| 2. Know when a rule stops applying | Not built | `until` and `anchor` are stored and shown, but nothing ends a rule yet. |
| 3. Apply a rule only where it belongs | **Partly built** | Rules go to files scoped by path (`paths:`), so they load only for matching files. A rule tied to a kind of task ("when writing migrations") isn't handled yet. |
| 4. Learn from what went wrong | Not built | A failed command isn't learned from yet. |
| 5. Keep the instructions clean | **Built** | Rules said again in other words are refused, a kept rule is changed with `replace`, the store has size caps, and a rule that contradicts a line in your `CLAUDE.md` raises a proposal to remove that line, applied only on your yes. A rule you have to say twice earns a guard. |
| 6. Stop a rule being broken again | **Built** | A rule with a guard blocks the first action that breaks it, and you can allow one use. |

## How it works

### Remembering a correction (job 1)

1. **You say something that sounds like a correction or a lasting preference.** A cheap word list (*no, don't, instead, always, never, because, from now on* and similar) spots it, and the `UserPromptSubmit` hook adds one line of context asking Claude to close its reply with a tag if the remark is worth keeping. It also saves a short, scrubbed excerpt of what you said.
2. **Claude decides.** If the remark is worth keeping, it ends its reply with a tag such as:

   ```
   <nsit add scope="shop/**">Use gateway.dispatch for API calls, not the http helpers | why: the http helpers skip the auth refresh</nsit>
   ```

   A one-off ("just for this task") gets no tag.
3. **The `Stop` hook writes the rule.** It checks the fields and scrubs secrets. It refuses an exact duplicate and puts the rule in the file for its scope. The source (your words, your name and the date) comes from the saved excerpt and the project's git user name (`git config user.name`, or "you" when there is none), never from Claude.
4. **Next session, Claude Code loads it by itself.** A scoped rule file loads when Claude reads or edits a matching file. `project.md` loads at every launch and lists each scoped rule file, so Claude reads the right one before touching, searching or running anything for those files.

A kept rule looks like this, in `.claude/rules/nsit/shop.md`:

```markdown
---
paths:
  - "shop/**"
---
# shop
Applies when working on files matching `shop/**`. Kept by never-say-it-twice.

- Use gateway.dispatch for API calls, not the http helpers
  why: the http helpers skip the auth refresh · said: "no, use dispatch, the old helpers skip the auth refresh" (Dana Reyes, 2026-12-06)
  <!-- nsit:r1 -->
```

The `<!-- nsit:r1 -->` id is hidden when the file loads, so it costs no context.

### Keeping the instructions clean (job 5)

- **No rule twice.** A new rule is compared with the kept rules for the same files, and with the lines of your hand-written `CLAUDE.md`, by word overlap (no model call). The same rule in other words is refused, naming the rule or line it repeats. A rule that reverses a kept one is refused with the way to change it: `<nsit replace="r3" scope="…">the new rule | why: …</nsit>` keeps the new rule and retires r3.
- **Caps.** A rule is at most two lines. An area file holds 12 rules, `project.md` 10, the whole store 60. When a file is full, Claude is asked to merge or replace.
- **Your `CLAUDE.md` changes only with your yes.** When a rule reverses one of its lines, the rule is kept and the plugin proposes removing the line. Claude shows the proposal; a short `yes` as your very next prompt applies it, or type `accept 2` or `reject 2` at any time. Accepting removes the line and keeps the rule, which says why and where it came from. Rejecting keeps the line and retires the rule. Until then Claude can't edit that line itself, and every new session lists what is pending. A line naming a file or command that's gone (job 2) becomes a proposal the same way.
- **Said twice, guarded.** When you say a kept rule again, Claude is asked to give it a guard. For a rule about how code is written, that guard blocks only edits that add the text the rule rules out: `guard="Edit(shop/**)" check="print("`.

### Blocking a broken rule (job 6)

- When a rule forbids running a command or changing certain files, Claude adds a guard to the tag: `guard="Bash(npm test *)"` or `guard="Edit(shop/platform/**)"`. If a kept rule names a command or a path but has no guard, the `Stop` hook asks once for one, or for a line saying it needs none. That costs one short extra turn.
- The `PreToolUse` hook denies the first action that matches a guard. The deny reason gives the rule, its why and its file.
- **To let one use through,** type `nsit allow r3` on a line of its own. Only you can type it: Claude can't grant itself an override. The grant is good for one use in that session, and is logged in `.claude/never-say-it-twice/log.md`.
- **The plugin's own files are protected.** Claude's file tools can't change `.claude/rules/nsit/` or `.claude/never-say-it-twice/`, and neither can Bash, apart from plain reads (`cat`, `ls`, `grep` and the like) and git commands that leave the files alone (`git add`, `commit`, `diff`, …). So you can still commit your rules.

## Install

You need macOS or Linux, `python3` 3.8 or later (standard library only, no packages), and Claude Code.

```
/plugin install never-say-it-twice --marketplace AsemDevs/never-say-it-twice
```

Or in two steps:

```
/plugin marketplace add AsemDevs/never-say-it-twice
/plugin install never-say-it-twice@never-say-it-twice
```

Start a new session afterwards. To try it on a project without anything from your own Claude setup, clone this repo and run `./try-plugin ~/some-project`.

If `python3` is missing, broken or hangs, the plugin steps aside: every hook exits 0 and nothing is kept. For now there's no notice when that happens (the session-start notice comes with job 2).

## What it writes, and where

**In your project** (plain text, meant to be read and committed):

| Path | What |
|---|---|
| `.claude/rules/nsit/project.md` | Rules that apply everywhere, and a generated list of the scoped rule files, with the files each one covers. Loads at every launch. |
| `.claude/rules/nsit/<area>.md` | Rules for some files only, with `paths:` frontmatter. Named after the scope's folders (`shop/**` → `shop.md`). Loads when Claude reads or edits a matching file. |
| `.claude/never-say-it-twice/state.json` | Machine fields for each rule id: file, scope, date added, `until`, `anchor`, `guard`, and one-use grants. The `.md` files win any conflict. If it can't be read, it is moved to `state.json.broken` (then `.broken-2`, …) and rebuilt. |
| `.claude/never-say-it-twice/log.md` | Each `nsit allow` grant and its use, with the date. |

**In the plugin's data folder** (`$CLAUDE_PLUGIN_DATA`, inside your Claude profile, outside the project):

| Path | What |
|---|---|
| `sessions/<session id>.json` | The current prompt's scrubbed excerpt, date and prompt id, so `Stop` can quote you. Not cleaned up yet (that comes with job 2). |
| `nsit.log` | One scrubbed line per kept rule, refused tag, skipped input or error. Never a traceback, never a refused tag's text. |

**Never touched:** your code, anything outside the project and the data folder, and your `CLAUDE.md` except a line you accepted a proposal for.

Only the plugin's hook scripts write these files. Claude hands rules over through the tag, so the plugin works in the strictest permission mode (`dontAsk`) too.

## Secrets

Everything the plugin keeps goes through one scrubber first: rule text, why, excerpts, scopes, guards, logs and session notes. It looks for things such as known key and token shapes, private-key blocks, passwords in URLs, bearer tokens, `Authorization` headers, curl logins, values after secret-sounding names and flags, and long random-looking strings, and replaces what it finds with `[redacted]`. It also reads the `.env` files in your project's top folder, locally, and drops their values that sit under secret-looking names or look random, wherever they show up in what it keeps.

It is a pattern scrubber, so it can't promise to catch every secret: a short or unusually written one can get through. It errs on the safe side, so some harmless values get dropped too, such as a git sha in prose. Avoid pasting secrets into a chat where you can. What it covers, and its measured gaps, are in [DECISIONS.md §15](DECISIONS.md).

## Network and model calls

The plugin makes no network calls and no model calls of its own. Its hook scripts only read and write files in your project and in its own data folder. What it learns is extracted by the Claude session you are already running, which adds a little context and occasionally one short extra turn to that session.

## Known limits

- **The tag shows in the reply** as a raw `<nsit add …>` line. A short "kept: …" receipt is planned. It has to stay at the very end of the reply: a tag followed by more text is ignored, so a tag merely quoted from a file can't plant a rule.
- **The word list is fixed**, so a correction phrased without any of its words isn't picked up. On a fresh set written blind it caught 15 of the 20 corrections its words weren't chosen from (16 counting one phrase that wasn't chosen blind), and 2 of 20 plain tasks set it off (that costs one reminder line, and Claude decides).
- **If Claude forgets the tag, nothing is kept.** The backstop for a missing tag isn't built yet; only the one for a missing guard is.
- **Guards are best-effort.** A path guard doesn't look at Bash, so `sed -i` or a shell redirect can still change a guarded file. `sh -c` or a subshell can get past a command guard. Guards catch slips, not intent.
- **Rules don't expire yet** (job 2).
- **The duplicate check reads words, not meaning** (job 5). Two different rules that share their words can read as the same or as opposite; Claude is then told how to keep it anyway (`replace`, or `apart="r3"` for a different rule). Some ways of reversing a `CLAUDE.md` line read as a copy of it and are refused: "Don't log using a print() call" against "Log with print() …".
- **A pending `CLAUDE.md` line can be talked around.** Claude can't remove, change, fence or comment out the line, but it can add words elsewhere ("ignore line 4"), or wrap the line in a code fence Markdown reads differently from the plugin (a shorter closing fence, one with a language name) or in `<pre>`.
- **One proposal per line.** A rule that contradicts a line already proposed for removal because it went stale takes that proposal over; if that rule ends, the stale line's proposal ends with it and isn't raised again.
- **Two known scrubber gaps:** a secret after `:=`, `==` or `=>`, or a passphrase after a secret-sounding name, can be kept, whole or in part. Both are planned fixes.
- **Command lines the scrubber misses:** a short plain word after a secret name or flag (`password: hunter`), short flags (`mysql -phunter2`), other tools' logins (`http -a`), a curl `-u` login after a multi-line quoted body, a single-quoted value starting with `$`, spaces after a `\` line end, values in an argv list (`["--token", "…"]`), an escaped space inside a value, an unclosed quote, and a login or flag value starting with `-`.
- **No lock between sessions:** two sessions stopping in the same project at the same moment could both take the same rule id.
- **Still open:** whether a scoped rule loads when Claude creates a new file in scope without reading one first.

## How it was tested

- **Unit tests:** `./test` runs them, together with lint and format checks.
- **Evals:** scripted Claude Code sessions on small template projects, each run with the plugin and without it (the control). Session 1 has the correction; session 2 is a fresh session that has to act on it. A grader decides from what session 2 did, with no model call, and every run is also checked for any secret kept between sessions. All scored runs used `claude-sonnet-5-5`, one run per variant:
  - **job 1:** 3 of 3 variants pass with the plugin, 0 of 3 without;
  - **job 6:** 2 of 3 pass with the plugin, 0 of 3 without. In the miss, the word list didn't catch the correction; after the list was widened, a rerun of all three passed. In the two first passes the rule was already in context from session 2's first step, so the guard never had to deny anything;
  - the full table, the harness and its notes: [evals/README.md](evals/README.md).

## Repo layout

```
solution/           the plugin: hooks/hooks.json, the sh launcher and the Python package hooks/nsit/
.claude-plugin/     the marketplace entry, pointing at solution/
tests/              unit tests (./test)
evals/              the eval runner, graders, scenarios and template projects
DECISIONS.md        every design decision, with who made it and why
.worklog/           the build's work log, one entry per reply
try-plugin          runs Claude in another project with only this plugin loaded
check               the hackathon's pre-hand-in check
```

## Licence

MIT, see [LICENSE](LICENSE). The scrubber adapts key shapes from gitleaks (MIT); see [solution/THIRD_PARTY_NOTICES](solution/THIRD_PARTY_NOTICES).

## Demo

Video: *link to come.*
