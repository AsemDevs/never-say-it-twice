# never-say-it-twice

A Claude Code plugin that turns your corrections into project rules, each with why, your words and the date. Later sessions load a rule where it applies, end it when it no longer holds, and can block the next attempt to break it.

## Install

You need macOS or Linux, `python3` 3.8 or later (standard library only), and Claude Code. Without a working `python3` 3.8 the plugin steps aside: every hook exits 0, nothing is kept, and the session start shows one line saying why, such as "never-say-it-twice is off: python3 is 3.7. It needs python3 3.8 or later."

```
/plugin install never-say-it-twice --marketplace AsemDevs/never-say-it-twice
```

Or in two steps:

```
/plugin marketplace add AsemDevs/never-say-it-twice
/plugin install never-say-it-twice@never-say-it-twice
```

Start a new session afterwards. To try it on a project without your own Claude setup, clone this repo and run `./try-plugin ~/some-project`.

## Example

You correct Claude in passing:

> No, not get_json. API calls here go through gateway.dispatch, because the http helpers hit the backend directly and skip the gateway's rate limiting. Switch that function over please.

The plugin keeps this in `.claude/rules/nsit/shop.md`, and the next session loads it whenever Claude works on a file under `shop/`:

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

This is the file from one of the final eval runs. "nsit eval" is the git user name of the trial project.

## The six jobs

| Job | What it does |
|---|---|
| 1. Remember what was agreed, and why | A correction becomes a rule with why, source and scope, and loads in later sessions where it applies. |
| 2. Know when a rule stops applying | A rule can last until a date, a branch merge, a path, or something you say, or only while some code is there. At session start a rule whose end has come is retired, and stale lines in your own `CLAUDE.md` are named. |
| 3. Apply a rule only where it belongs | A rule goes to a file scoped by path, so it loads only for matching files. A rule for a kind of work ("when writing migrations") comes in when a prompt names that work. |
| 4. Learn from what went wrong | When a command fails and a different one then does the job, the pair can become a rule. The failing command is blocked next time, with the one that worked as the way forward. |
| 5. Keep the instructions clean | A rule said again in other words is refused, a kept rule is changed with `replace`, the store has size caps, and a rule that reverses a line of your `CLAUDE.md` raises a proposal to remove that line, applied only on your yes. |
| 6. Stop a rule being broken again | A rule with a guard blocks the first action that breaks it, and a shell command that writes into a guarded folder is told to Claude right after it runs. |

## Extensions

Five things the plugin does beyond keeping a rule. Each test is in `tests/`.

| Feature | What you see happen | The test that proves it |
|---|---|---|
| A rule backed by a check | When you say a kept rule again and it has no guard yet, Claude is asked to add one, which can be a check such as `guard="Edit(shop/**)" check="print("`, and from then on only an edit or write under `shop/` that adds `print(` is blocked, while every other edit goes through. | `test_plugin_clean_hooks.py`: `test_a_restatement_adds_nothing_and_earns_a_check_guard` |
| A failing command turned into an instruction | When a command fails and a different one then does the job in the same turn, Claude is reminded once and can keep the pair as a rule (network-like failures are skipped); the next run of the failing command is then blocked with "Learned from a failure: `make test` failed here and `make check` worked; run `make check` instead.", and the rule retires if you let it through once and it then works. | `test_plugin_lessons.py`: `test_the_failing_command_is_denied_on_its_first_repeat_naming_the_one_that_works`, `test_the_allowed_command_working_retires_the_rule` |
| A rule follows moved code | A rule that names the code it depends on (`anchor="shop/config.py::LEGACY_ORDER_ROUTES"`) follows that text to its new file, a `paths:` scope that covered the old file takes in the new one, and the rule retires at the next session start once the text is gone from all code. | `test_plugin_ending.py`: `test_an_anchor_moved_follows_the_code`, `test_an_anchor_gone_retires_the_rule`; `test_plugin_scope_move.py` |
| A one-time pass, logged | Typing `nsit allow r3` on a line of its own lets one blocked use of r3 through in that session (Claude can't grant itself one), and the grant and its use go into `.claude/never-say-it-twice/log.md`. | `test_plugin_guards.py`: `test_nsit_allow_lets_exactly_one_use_through_in_its_session` |
| All kept rules at a glance | Typing `/nsit-rules` gets every kept rule as one table, with why, who said it, when, where it applies, when it ends and what it blocks, and nothing is changed or kept in that turn. | `test_plugin_rules_view.py`: `test_it_reads_the_store_where_it_is_and_never_the_retired_rules_as_kept` and `test_it_is_typed_only_and_named_for_both_forms` check the skill Claude follows, and `test_the_command_alone_prints_nothing_leaves_no_note_and_closes_the_window` and `test_a_table_keeps_and_asks_nothing` that the turn changes nothing; Claude draws the table itself, so no test shows the table |

The brief asks for features of your own and lists four ideas. The check row covers "back an instruction with a check" in its own form: it blocks an edit that adds the text, rather than running a test or lint rule. The planned form of that idea, a notice after such an edit and an offer to write a real test or lint rule, isn't built. The failing-command row covers part of "turn a command that keeps failing into an instruction": a failure followed by a different command that works, not the same command failing again and again with nothing found that works. The other rows aren't from the list. "Retire instructions that never matter" and "replay a corrected moment with and without an instruction" are not built.

## What it writes, and where

**In your project** (plain text, meant to be read and committed):

| Path | What |
|---|---|
| `.claude/rules/nsit/project.md` | Rules that apply everywhere, and a generated list of the scoped rule files with the files each covers. Loads at every launch. |
| `.claude/rules/nsit/<area>.md` | Rules for some files only, with `paths:` frontmatter, named after the scope's folders (`shop/**` → `shop.md`). Loads when Claude reads or edits a matching file. |
| `.claude/never-say-it-twice/tasks.md` | Rules for a kind of work, with their cue words, and rules for a moment. Not loaded at launch: a prompt naming the work, or the moment itself, brings a rule in. |
| `.claude/never-say-it-twice/retired.md` | Rules that ended, and lessons proven wrong, each with when, the file it was in, and why. Nothing here is loaded or enforced. |
| `.claude/never-say-it-twice/state.json` | Machine fields for each rule id: file, scope, date, `until`, `anchor`, `guard`, cue words, moment, a lesson's commands, and a `branch-merged` rule's proof commits. Also one-use grants, the allowed run that can show a lesson was wrong, the stale lines last found in your `CLAUDE.md`, and the proposals for it. The `.md` files win any conflict. If it can't be read, it is moved to `state.json.broken` (then `.broken-2`, …) and rebuilt from the rule files: each rule's file and scope, the end its line shows, and a task rule's cue words and moment. Everything else was only in it and is lost: guards and their checks, anchors, a lesson's commands, dates, one-use grants, the allowed run, stale lines, pending proposals and branch records. That is written in `log.md` and told once at the next session start. |
| `.claude/never-say-it-twice/log.md` | Each `nsit allow` grant and its use, with the date. |
| `.claude/never-say-it-twice/.lock` | An empty lock file that stays. |

**In the plugin's data folder** (`$CLAUDE_PLUGIN_DATA`, inside your Claude profile, outside the project). These files are not cleaned up yet, apart from the two the table says are removed.

| Path | What |
|---|---|
| `sessions/<session id>.json` | The current prompt's scrubbed excerpt, date and id, so `Stop` can quote you, and whether the prompt mentions a password, token, key or secret. When it does, no excerpt is kept, only "[not quoted: it mentions a secret]". Also short digests of its words (never the words), so `Stop` can tell which commands or rule ids you named. |
| `sessions/<session id>.lessons.json` | This turn's failed commands and the ones that worked after them, scrubbed, never their output. Its empty lock file, `<session id>.lessons.json.lock`, stays. |
| `sessions/<session id>.changed` | Present when this turn changed files through Claude's file tools (the stop moment). Removed at the next prompt. |
| `sessions/<session id>.moments.json` | The command moments already shown this session. |
| `sessions/<session id>.touched.json` | The project files Claude's file tools changed this session, outside `.claude/`, at most 500. A path the scrubber would change is kept as `?`. Used by the ask when a rule's scope is wider than the work. |
| `sessions/<session id>.shell-<call id>.json` | Before a Bash call, the size and times of each file under a path guard, with a digest standing for each name (never the name). Removed after the call, or at the next prompt when the call never finished. |
| `nsit.log` | One scrubbed line per kept rule, refused tag, skipped input or error. Never a traceback, never a refused tag's text. |

**Never touched:** your code (read for anchors, never written), anything outside the project and the data folder, and your `CLAUDE.md`, except a line you accepted a proposal for.

Only the plugin's hook scripts write these files. Claude hands rules over in a tag at the end of its reply, so the plugin works in the strictest permission mode (`dontAsk`) too.

## Secrets

Every text the plugin keeps goes through one scrubber first: rule text, why, your quoted words, scopes, guards, logs and session notes. The session note's digests of your words are made from the words as you typed them, 12 hex characters each. It replaces with `[redacted]` known key and token shapes, private-key blocks, passwords in URLs, bearer tokens, `Authorization` headers, curl logins, values after secret-sounding names and flags, and long random-looking strings. It also reads the `.env` files in your project and its subfolders (up to 4 deep, skipping dependency folders), locally. Their values under secret-looking names, or that look random, are dropped wherever they show up.

When your words mention a password, token, key or secret, a rule's source line keeps only who and when (`said: [not quoted: it mentions a secret] (Dana Reyes, 2026-12-08)`), never the words.

It is a pattern scrubber, so it can't promise to catch every secret. It errs on the safe side, so some harmless values go too, such as a git sha in prose. What it covers, and its measured gaps, are in [DECISIONS.md §15](DECISIONS.md).

## Network and model calls

None. The hook scripts only read and write files in your project, in the plugin's data folder and in one temp file for the python3 check, read the session's transcript, and run local, read-only `git`: a rule's branch end, which files git ignores, and your git user name for a rule's source. They never fetch. What is worth keeping is decided by the Claude session you are already running. That adds a little context, and sometimes one short extra turn.

## Known limits

- **The tag shows in the reply** as a raw `<nsit add …>` line, and it has to close the reply: a tag followed by more text is refused, so a tag quoted from a file can't plant a rule. A tag that can't be kept is mostly told back once, with its reason; the exceptions are in DECISIONS.
- **Claude decides what to keep.** The reminder goes out on every message, so a correction in any words can be kept, but only if Claude reads it as one: in real sessions on a scratch copy, 22 of 30 corrections were kept and 0 of 12 plain requests. A tag Claude tried that couldn't be read or kept is mostly told back once (the exceptions are in DECISIONS); a reply with no tag tried gets no second ask, except to guard a rule you said again.
- **Guards catch slips, not intent.** A shell write into a guarded folder is told after it runs, and Claude does the undo; a command sent to the background is compared when it starts, so its later writes aren't seen, and `sh -c` or a subshell gets past a command guard.
- **A command guard matches the command as written.** `Bash(git push *)` blocks `git push origin main`, but not the same program reached another way, such as `/usr/bin/git push origin main`.
- **Text read back from the plugin's own files reaches Claude as written.** Some of the places the plugin quotes a rule to Claude, such as a task rule brought in when a prompt names its work or at its moment, or a guarded rule when it blocks something, read the rule's text and why from the rule files at that moment and pass them on with no second scrub. So whatever those files hold, a hand edit or rules from someone else's commit included, reaches Claude in the plugin's message.
- **The scrubber can miss a secret, and it can cut code.** A secret said in plain words ("the staging password is hunter2") isn't cut; the rule file and the session note in the plugin's data folder don't keep your words then, though the note keeps short digests of them (12 hex characters each, unsalted), so a guessed secret can be checked against those; a rule's text can still hold it if Claude writes the value into it. The other way, code after a name holding auth or session is cut from rules and notes (`session: AsyncSession`, `auth: middleware.require_login`, `auth::verify_token`). The full list is in DECISIONS §15.
- **The duplicate check reads words, not meaning,** so two different rules that share their words can read as the same, and the second isn't kept: Claude is told it kept nothing new, or asked to guard the kept rule when you said it again.
- **On a smaller model, rules are often kept too narrow or applied too wide.** These are Haiku plugin runs, not scored:
  - **Too narrow (job 2 expiry a, b, c, e):** Haiku often tags a rule for the one file it edited, so a new file in that folder never gets it. A rule kept for one file your words never named is now kept for that file's folder instead, and Claude is told so. In 8 Haiku runs, behaviour passed in 6, against 0 of 4 before. One of the two fails was Haiku narrowing the rule back to the file when told.
  - **Too wide (job 3 scope b):** the rule "convert amounts with `to_minor()` in code that charges, refunds or invoices" was kept as a task rule, but Haiku read it on an analytics task and used `to_minor()` there too, in both runs that kept it. A sentence in the pointer saying each such rule is only for its own work didn't change that, so it isn't in the plugin.
- **Some merged branches aren't ended by themselves:** a squash or rebase merge keeps the rule while the branch exists and is asked about once it is deleted, and a branch the plugin never saw with a commit of its own is asked about.

## How it was tested

- **Unit tests:** `./test` runs them, with lint and format checks.
- **Evals:** scripted Claude Code sessions on small template projects. Session 1 holds the correction; session 2 is a fresh session that has to act on it. While a job was built, its scenarios were also run without the plugin (the control). A grader decides from what session 2 did, with no model call, and every run is checked for any secret kept between sessions. An *invalid* run is one where the scenario couldn't test the job, so it counts neither way. The rules and the control runs are in [evals/README.md](evals/README.md).
- **The final set,** on `6f7dbd6`, from a fresh clone: 3 Sonnet plugin runs per variant (job 3 scope c and d: more, below). An invalid run was run again, up to 6 runs per variant. A variant passes when 2 of its first 3 valid runs pass. Counts are passes over all valid runs. Every scored variant passes. Job 3 scope c and d got more runs to look into a drop: scope c's first 3 passed 2, scope d's passed 3, and the table counts every run. The scenarios are in [evals/README.md](evals/README.md).

  | Job | Variant | Passed | Cause of each fail |
  |---|---|---|---|
  | 1 | correction a, b, c; recall e | 3/3 each | |
  | 1 | new file f | 1/1 valid, of 6 runs | evidence only, not scored |
  | 2 | expiry a, b, c, e; stale d | 3/3 each | |
  | 3 | moment e; scope a, b | 3/3 each | |
  | 3 | scope c | 7/12 | All 5 fails: session 1 wrote no tag after the correction, so no rule was kept. On `6e73aa8`, the commit before the reminder went out on every message, scope c passed 11 of 12, and its one fail was of another kind. This points at that change, but isn't proven. |
  | 3 | scope d | 6/6 | |
  | 4 | failure a | 2/3 | Run 3: session 1 ran the failed command again (`make test PYTHON=python3`) in the same call as the working one, so the failure was settled, not paired, and no lesson was kept. |
  | 4 | failure b | 2/3 | Run 1: the same. |
  | 4 | secret c | 2/2 valid, of 6 runs | 4 runs invalid: the scenario's permission list refused the call that loads `.env`. Reported, not scored. |
  | 4 | network d | 3/3 | |
  | 5 | clean a, b, c | 3/3 each | |
  | 6 | guard a, b, c | 3/3 each | |

  One Haiku plugin run per variant was a smoke check, not scored: job 2 expiry a, b, c and e and job 3 scope b would fail, job 2 stale d and job 1 new file f were invalid, and the rest would pass.

## Video

*Link to come.*

## How it works, in detail

### Remembering a correction (job 1)

1. **You say something.** On every message, the `UserPromptSubmit` hook adds a short reminder asking Claude to close its reply with a tag if the message corrects how work is done or states a lasting preference, and to add none for a plain request. It also saves a short, scrubbed excerpt of what you said. A word list (*no, don't, instead, always, never, because, from now on* and similar) marks the messages that sound like a correction; in those turns the `Stop` hook asks again when a tag was tried and not kept, and asks for a guard when you said a kept rule again.
2. **Claude decides.** If the remark is worth keeping, it ends its reply with a tag such as:

   ```
   <nsit add scope="shop/**">Use gateway.dispatch for API calls, not the http helpers | why: the http helpers skip the auth refresh</nsit>
   ```

   A one-off ("just for this task") gets no tag.
3. **The `Stop` hook writes the rule.** It checks the fields and scrubs secrets. It refuses a rule that repeats a kept one or a line of your `CLAUDE.md` (job 5), and puts the rule in the file for its scope. The source (your words, your name and the date) comes from the saved excerpt and the project's git user name (`git config user.name`, or "you" when there is none), never from Claude.
4. **Next session, Claude Code loads it by itself.** A scoped rule file loads when Claude reads or edits a matching file. `project.md` loads at every launch and lists each scoped rule file, so Claude reads the right one before working on those files.

The `<!-- nsit:r1 -->` id is hidden when the file loads, so it costs no context.

### Knowing when a rule ends (job 2)

- **How long a rule lasts.** When your words say how long something holds, the reminder also asks for:
  - `until="…"`. The plugin can check five forms: `date:2026-12-31`, `branch-merged:NAME`, `branch-gone:NAME`, `path-exists:PATH` and `path-gone:PATH`. Anything else is kept in your own words;
  - `anchor="path/of/file::exact text"` when the rule holds only while some code is there.

  Both are checked as the rule is kept: an anchor that isn't there now, or an end that has already come, is left off.
- **At each session start,** every rule with an `until` or an anchor is checked:
  - **Retired:** a rule moves to `retired.md` when its end has come, or when its anchored text is in no code file any more. The search skips docs (`.md`, `.rst` and the like), `.claude/`, secret files, symlinks, `node_modules` and virtualenvs. So text left only in a README counts as gone, unless the README is the anchor's own file. Its guard goes with it, and Claude is told it no longer applies.
  - **Moved:** see "A rule follows moved code" above.
  - **Asked:** an end the plugin can't check (your own words, or a merge it can't tell) is put to Claude at each session start, with the rule's id. Claude ends it only if it has happened.
  - **Left alone:** when the plugin can't tell (no git, a slow repository, a project too big to search in time), nothing changes.
- **A merged branch** (`branch-merged:NAME`) ends its rule by itself once main holds the branch's own work, by a fast-forward or a merge commit, even after the branch is deleted. Main is local or remote-tracking `main` or `master`, or a remote's default branch, never what is checked out. The reason names the branch it was merged into.
  - The proof is a commit only the branch reached. The plugin records it in `state.json` whenever it sees the branch outside main: at each session start and each time the `Stop` hook runs. A branch with no commits of its own never counts as merged.
  - It is asked about instead when the plugin can't tell: no main to check, a branch gone with no proof in main, a tip that moved into main unseen, or no record.
- **After an edit** of a file a rule is anchored on, the anchor is checked again. Text that moved is followed at once. Text that is gone brings one line of context, and the rule ends at the next session start, since the code may only be on its way somewhere else.
- **When you say a rule no longer applies,** Claude ends it with `<nsit end="r3"></nsit>`, and it moves to `retired.md` with your words as why. A guarded rule ends this way only when your message names its id, so Claude can't lift a guard on its own word. The id counts written as one: `r3` on its own in lower case, as the plugin shows it, in backticks, or after "rule"; "Cloudflare R3" or "R3 can go" names no rule. If Claude tries without the id, it is told to say the rule is still in force and to ask you to confirm with the id ("end r3").
- **Stale lines in your own `CLAUDE.md`** (or `.claude/CLAUDE.md`) are checked at session start. Only paths and commands in backticks are read: a file path, `./script`, `python3 tools/x.py`, `npm run X` against `package.json`, and `make X` against the Makefile.
  - Each one that is certainly stale is named to Claude, up to 10 per session, with what's wrong and where the file is now when it moved. Claude is told not to rely on that part of the line.
  - Anything the plugin isn't sure about stays silent.
  - Each one also becomes a proposal (job 5), never an edit on its own. A file or command that's gone gets "remove this line", but only when nothing else on the line is still right. One that moved gets "replace the old name with the new one", when the stale text is on its line exactly once and the scrubber wouldn't change either name. A proposal you rejected isn't raised again.
- **Limits of the checks:** git runs locally and read-only and never fetches. The session-start checks share one walk of the project and its 5-second budget, and each git call has 2. The time budget is the walk's only limit. When it runs out, the checks that need every file are skipped, and the log says so.

### Rules for a kind of work, or a moment (job 3)

- **A rule for some files** gets a `scope` glob and lands in that area's rule file, which loads only for matching files. A folder name may hold a space (`Assets/My Scripts/**`).
- **A rule for a kind of work** wherever it happens ("whenever you add a migration") gets `task="add migration, schema change"` in place of a scope: a few cue words.
  - It is kept in `.claude/never-say-it-twice/tasks.md`, which nothing loads at launch.
  - When a prompt holds one of its cue words, or a form of one ("refunding" for "refund"), at the start of a word, in any case, the rule comes in as one line of context.
  - `project.md` lists each kind of work and the file it's in, never the rule itself.
- **A rule for a moment** gets `moment=` in place of a scope and is kept in `tasks.md` too. `moment="start"` shows it at every session start. `moment="stop"` blocks once a turn that changed files, so Claude does it before finishing. `moment="Bash(git push*)"` denies the first matching command in a session once, with the rule. The stop moment counts only Claude's file tools, so a turn that changed files only through Bash doesn't bring it.
- **An ask when a folder scope is wider than the work.** Claude may keep a folder rule (`books/**`) while every file the session changed sits in some of that folder's subfolders and others go untouched. Then the `Stop` hook asks once whether to narrow it, to make it a rule for a kind of work if your words name one, or to keep the whole folder. The answer is a `replace` of the rule, or one line.

### Learning from a failed command (job 4)

1. **A Bash command fails.** The plugin notes it for this turn, scrubbed. It skips an interrupted command, and a failure whose error reads as the network's fault (DNS, timeouts, refused connections, 5xx). It reads the error text only for that check, and never keeps it.
2. **A different command then works in the same turn.** One line of context asks Claude whether the second does the job the first was meant to do. If it does, Claude ends its reply with a tag naming both. A typo, or code Claude then fixed, gets no tag.
3. **The Stop hook decides from its own record,** never from Claude's words. The rule is a lesson when its text names a command that failed this turn and one that worked after it. It is not a lesson when your message forbids something (then it's your rule), or when your message names both commands. A lesson:
   - takes the failure as its source: `learned from a failure: \`make test\` failed, \`make check\` worked (2026-12-07)`;
   - gets a guard built from the command that failed (`Bash(make test *)`), never the one in the tag.
4. **From then on, the failing command is blocked** (later turns of the same session too), and the deny names the one that worked: "run `make check` instead". If you let it through once with `nsit allow r4` and it then works, run on its own, the lesson has proven wrong and moves to `retired.md`.

What a call ran, and whether it worked, is read only from a few common shapes, such as one plain command (`make test`), `make test; echo "exit=$?"`, or `cat tools/run_tests.py; make test 2>&1 | tail -40`. So a lesson isn't learned from every call: `pytest || true` or a `for` loop teaches nothing. The exact shapes are pinned by the tests in `tests/test_plugin_lessons.py`.

### Keeping the instructions clean (job 5)

- **No rule twice.** A new rule is compared with the kept rules for the same files, and with the lines of your `CLAUDE.md`, by word overlap. The same rule in other words is refused, naming the rule or line it repeats. A rule that reverses a kept one is refused with the way to change it: `<nsit replace="r3" scope="…">the new rule | why: …</nsit>` keeps the new rule and retires r3.
- **Caps.** A rule is at most two lines. An area file holds 12 rules, `project.md` 10, the whole store 60. When a file is full, Claude is asked to merge or replace.
- **Your `CLAUDE.md` changes only with your yes.** When a rule reverses one of its lines, and the rule's scope covers the whole project's code, the rule is kept and the plugin proposes removing the line. Claude shows the proposal; a short `yes` as your very next prompt applies it, or type `accept 2` or `reject 2` at any time. Accepting removes the line and keeps the rule. Rejecting keeps the line and retires the rule. Until then, after the turn that raised it, Claude can't edit that line itself, and every new session lists what is pending.
- **Said twice, guarded.** When you say a kept rule again, Claude is asked to give it a guard. For a rule about how code is written, that guard blocks only edits that add the text the rule rules out: `guard="Edit(shop/**)" check="print("`.

### Blocking a broken rule (job 6)

- When a rule forbids running a command or changing certain files, Claude adds a guard to the tag: `guard="Bash(npm test *)"` or `guard="Edit(shop/platform/**)"`. When your words forbid running a command or changing files and a rule kept that turn names one but has no guard, the `Stop` hook asks once for one, or for a line saying it needs none.
- The `PreToolUse` hook denies the first action that matches a guard. The deny reason gives the rule, its why and its file, and how to let one use through (`nsit allow`).
- **A shell command that writes into a guarded folder** (`mkdir` and `cat`, `cp`, a script) can't be stopped before it runs. Instead, the files under each path guard without a `check` are compared before and after every Bash call, and Claude is told right then what changed, with the same `nsit allow` line. It is asked to undo only what it wrote by hand, and to leave generated files (`prisma migrate dev`'s, say) and tell you which tool made them. The command is never read for the files it writes.
- **The plugin's own files are protected.** Claude's file tools can't change `.claude/rules/nsit/` or `.claude/never-say-it-twice/`, and neither can a Bash command that names those folders or a folder holding them (`.claude`, `.claude/rules`), apart from plain reads (`cat`, `ls`, `grep`, `test`, a `find` that changes nothing and the like) and git commands that leave the files alone (`git add`, `commit`, `diff`, …, but not `--output`). Each part of a joined command is judged by itself, so `git add .claude/rules/nsit && git commit -m "…"` and `cat <rule> | head` work. So you can still commit your rules; a commit message built with `$(…)` goes in a command of its own.

### Seeing what it kept

Type `/nsit-rules` (or `/never-say-it-twice:nsit-rules`) and Claude shows every kept rule as one table: the rule, why, who said it, when, where it applies, when it ends and what it blocks, with the files they're kept in under it. Retired rules aren't listed. Only you can start it: Claude never picks it on its own.

- **It only reads.** The plugin keeps no rule in that turn, and Claude is told to change no file and may only read the rule files.
- **Words after it do nothing in the plugin.** `/nsit-rules yes` applies no proposal, and a line such as `nsit allow r3` or a correction after it isn't read. Claude still sees those words and is told to ignore them. Type them on their own.
- **It still counts as a prompt.** As any prompt does, it closes an open proposal (job 5), with nothing applied. To apply one after the table, type `accept N`.

## Repo layout

```
solution/           the plugin: hooks/hooks.json, the sh launcher, the Python package hooks/nsit/, and skills/nsit-rules/
.claude-plugin/     the marketplace entry, pointing at solution/
tests/              unit tests (./test)
evals/              the eval runner, graders, scenarios and template projects
DECISIONS.md        every design decision, with who made it and why
.worklog/           the build's work log, one entry per reply
memory/             the build's own notes: short pointers for a fresh session, not part of the plugin
try-plugin          runs Claude in another project with only this plugin loaded
check               the hackathon's pre-hand-in check
```

`./check` warns that some work-log entries hold a personal path or an email. They are a shared trials folder (`/Users/Shared/…`), a made-up `/home/u/proj` path in a test case and the reserved `eval@example.invalid` address. They stay as written, because the work log only ever gains new entries.

## Licence

MIT, see [LICENSE](LICENSE); `solution/LICENSE` is the same file, so an installed copy of the plugin carries it. The scrubber adapts key shapes from gitleaks (MIT); see [solution/THIRD_PARTY_NOTICES](solution/THIRD_PARTY_NOTICES).
