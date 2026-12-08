# never-say-it-twice

A Claude Code plugin that gives Claude a project memory. When you correct Claude in passing ("no, use `dispatch` for API calls, the old helpers skip the auth refresh"), it keeps that as a rule, with why, your words and the date, scoped to the files it's about. The next session has it loaded where it applies. When you say a command must not be run or a folder must be left alone, it blocks the next attempt instead of repeating the reminder.

It's built entirely from hooks. It calls no model and makes no network calls (see [Network and model calls](#network-and-model-calls)).

## The six jobs

| Job | Status | What it does today |
|---|---|---|
| 1. Remember what was agreed, and why | **Built** | A correction becomes a rule with why, source and scope, and loads in later sessions where it applies. |
| 2. Know when a rule stops applying | **Built** | A rule can last until a date, a branch, a path or something you say, or only while some code is there. At session start a rule whose end has come is retired, one whose code moved follows it, and stale lines in your hand-written `CLAUDE.md` are named. |
| 3. Apply a rule only where it belongs | **Built** | Rules go to files scoped by path (`paths:`), so they load only for matching files. A rule for a kind of work ("when writing migrations") comes in when a prompt names that work, and a rule for a moment (session start, before finishing, before a command) comes in at that moment. |
| 4. Learn from what went wrong | **Built** | When a command fails and a different one then does the job, the pair can become a rule learned from the failure. The failing command is blocked next time, with the one that worked as the way forward. |
| 5. Keep the instructions clean | **Built** | Rules said again in other words are refused, a kept rule is changed with `replace`, the store has size caps, and a rule that contradicts a line in your `CLAUDE.md` raises a proposal to remove that line, applied only on your yes. A rule you have to say twice earns a guard. |
| 6. Stop a rule being broken again | **Built** | A rule with a guard blocks the first action that breaks it, and you can allow one use. |

## How it works

### Remembering a correction (job 1)

1. **You say something.** On every message, the `UserPromptSubmit` hook adds a short reminder asking Claude to close its reply with a tag if the message corrects how work is done or states a lasting preference, and to add none for a plain request. A cheap word list (*no, don't, instead, always, never, because, from now on* and similar) marks the messages that sound like a correction: only those can make the Stop hook insist. The hook also saves a short, scrubbed excerpt of what you said.
2. **Claude decides.** If the remark is worth keeping, it ends its reply with a tag such as:

   ```
   <nsit add scope="shop/**">Use gateway.dispatch for API calls, not the http helpers | why: the http helpers skip the auth refresh</nsit>
   ```

   A one-off ("just for this task") gets no tag.
3. **The `Stop` hook writes the rule.** It checks the fields and scrubs secrets. It refuses a rule that repeats a kept one or a line of your `CLAUDE.md`, judged by word overlap (job 5), and puts the rule in the file for its scope. The source (your words, your name and the date) comes from the saved excerpt and the project's git user name (`git config user.name`, or "you" when there is none), never from Claude.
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

### Knowing when a rule ends (job 2)

- **How long a rule lasts.** When your words say how long something holds, the reminder also asks for:
  - `until="…"`. The plugin can check five forms: `date:2026-12-31`, `branch-merged:NAME`, `branch-gone:NAME`, `path-exists:PATH` and `path-gone:PATH`. Anything else is kept in your own words;
  - `anchor="path/of/file::exact text"` when the rule holds only while some code is there (a flag, a config key, a function).

  Both are checked as the rule is kept: an anchor that isn't there now, or an end that has already come, is left off.
- **At each session start,** every rule with an `until` or an anchor is checked:
  - **Retired:** a rule moves to `.claude/never-say-it-twice/retired.md` when its end has come (its date has come, its branch or path is gone, its path exists). It also moves when its anchored text is in no code file any more. The search skips docs (`.md`, `.rst` and the like), `.claude/`, secret files, symlinks, `node_modules` and virtualenvs (not `vendor/`, `dist/`, `build/` or `target/`). So text left only in a README counts as gone, unless the README is the anchor's own file, which is always read. It goes with why and when, and its guard goes with it. Claude is told it no longer applies.
  - **Moved:** an anchor whose text now sits in another file follows it. When the rule's `paths:` scope covered the old file, the scope widens to take in the new file. An old glob is dropped only when it no longer matches any file, so a wrong move only widens where the rule loads.
  - **Asked:** an end the plugin can't check (your own words, or a merge it can't tell) is put to Claude at each session start, with the rule's id. Claude ends it only if it has happened.
  - **Left alone:** when the plugin can't tell (no git, a slow repository, a project too big to search in time), nothing changes.
- **A merged branch** (`branch-merged:NAME`) ends its rule by itself once main holds the branch's own work, by a fast-forward or a merge commit, even after the branch is deleted. Main is local or remote-tracking `main` or `master`, or a remote's default branch, never what is checked out.
  - The proof is a commit only the branch reached. The plugin records it in `state.json` whenever it sees the branch outside main: at each session start and each time the `Stop` hook runs. A branch with no commits of its own never counts as merged.
  - It is asked about instead when the plugin can't tell: no main to check, a branch gone with no proof in main (deleted unmerged, or squash- or rebase-merged), a tip that moved into main unseen, or no record.
- **After an edit** of a file a rule is anchored on, the anchor is checked again. Text that moved to another file is followed at once. Text that is gone brings one line of context, and the rule ends at the next session start, since the code may only be on its way somewhere else.
- **When you say a rule no longer applies,** Claude ends it with `<nsit end="r3"></nsit>`, and it moves to `retired.md` with your words as why. A guarded rule ends this way only when your message names its id, so Claude can't lift a guard on its own word. The reminder mentions ending only once a rule has been kept.
- **Stale lines in your hand-written `CLAUDE.md`** (or `.claude/CLAUDE.md`) are checked at session start. Only the paths and commands in backticks are read: a file path, `./script`, `python3 tools/x.py`, `npm run X` against `package.json`, and `make X` against the Makefile.
  - Each one that is certainly stale is named to Claude, up to 10 per session, with what's wrong and where the file is now when it moved.
  - Anything the plugin isn't sure about stays silent.
  - Each one also becomes a proposal (job 5), never an edit on its own. A file or command that's gone gets "remove this line". One that moved gets "replace the old name with the new one", but only when the stale text is on its line exactly once and the scrubber wouldn't change either name; otherwise the line is only named. A proposal you rejected isn't raised again.
- **Limits of the checks:**
  - git runs locally and read-only, and never fetches, so a merge that exists only on the remote isn't seen until you fetch or pull;
  - the rule-ending checks and the stale-line check share 5 seconds, the stale-line check runs again for proposals with 5 more, and each git call has 2. In a very slow repository the session-start hook can pass its 10-second limit, and then Claude is told nothing at session start: not the rules that ended (they are still moved to `retired.md`), nor the pending proposals.

### Rules for a kind of work, or a moment (job 3)

- **A rule for some files** gets a `scope` glob and lands in that area's rule file, which loads only for matching files (job 1).
- **A rule for a kind of work** wherever it happens ("whenever you add a migration") gets `task="add migration, schema change"` in place of a scope: a few cue words.
  - It is kept in `.claude/never-say-it-twice/tasks.md`, which nothing loads at launch.
  - When a prompt holds one of its cue words (at the start of a word, in any case), the rule comes in as one line of context.
  - `project.md` lists each kind of work and the file it's in, never the rule itself.
- **A rule for a moment** gets `moment=` in place of a scope, and is kept in `tasks.md` too:
  - `moment="start"`: shown at every session start;
  - `moment="stop"`: when a turn changed files through Claude's file tools, the stop is blocked once with the rule, so Claude does it before finishing;
  - `moment="Bash(git push*)"`: the first matching command in a session is denied once with the rule. Run again, it goes through.

### Learning from a failed command (job 4)

1. **A Bash command fails.** The plugin notes it for this turn, scrubbed, in the plugin's data folder. It skips:
   - an interrupted command;
   - a failure whose error reads as the network's fault (DNS, timeouts, refused connections, 5xx).

   It reads the error text only for that check, and never keeps it.
2. **A different command then works in the same turn.** One line of context asks Claude whether the second does the job the first was meant to do. If it does, Claude ends its reply with a tag naming both. A typo, or code Claude then fixed, gets no tag.
3. **The Stop hook decides from its own record,** never from Claude's words. The rule is a lesson when its text names a command that failed this turn and one that worked after it. It is not a lesson when your message forbids something (then it's your rule, with your words as its source), or when your message names both commands. A lesson:
   - takes the failure as its source: `learned from a failure: \`make test\` failed, \`make check\` worked (2026-12-07)`;
   - gets a guard built from the command that failed (`Bash(make test *)`), never the one in the tag.
4. **From then on, the failing command is blocked** (later turns of the same session too), and the deny names the one that worked: "run `make check` instead". Type `nsit allow r4` to let it through once. If it then works, run on its own with no pipe, list or redirect, the lesson has proven wrong. It moves to `retired.md`.

What a call ran, and whether it worked, is read only from a few plain shapes: one command, optionally after read-only looks (`ls;`), an env load (`set -a; . ./.env; set +a;`, counted only when the command worked) or `cd dir &&`, with an optional `2>&1`, `| tail -N` or `; echo "exit=$?"`. Any other call teaches nothing.

### Keeping the instructions clean (job 5)

- **No rule twice.** A new rule is compared with the kept rules for the same files, and with the lines of your hand-written `CLAUDE.md`, by word overlap (no model call). The same rule in other words is refused, naming the rule or line it repeats. A rule that reverses a kept one is refused with the way to change it: `<nsit replace="r3" scope="…">the new rule | why: …</nsit>` keeps the new rule and retires r3.
- **Caps.** A rule is at most two lines. An area file holds 12 rules, `project.md` 10, the whole store 60. When a file is full, Claude is asked to merge or replace.
- **Your `CLAUDE.md` changes only with your yes.** When a rule reverses one of its lines, the rule is kept and the plugin proposes removing the line. Claude shows the proposal; a short `yes` as your very next prompt applies it, or type `accept 2` or `reject 2` at any time. Accepting removes the line and keeps the rule, which says why and where it came from. Rejecting keeps the line and retires the rule. Until then Claude can't edit that line itself, and every new session lists what is pending. A line naming a file or command that's gone (job 2) becomes a proposal the same way.
- **Said twice, guarded.** When you say a kept rule again, Claude is asked to give it a guard. For a rule about how code is written, that guard blocks only edits that add the text the rule rules out: `guard="Edit(shop/**)" check="print("`.

### Blocking a broken rule (job 6)

- When a rule forbids running a command or changing certain files, Claude adds a guard to the tag: `guard="Bash(npm test *)"` or `guard="Edit(shop/platform/**)"`. If a kept rule names a command or a path but has no guard, the `Stop` hook asks once for one, or for a line saying it needs none. That costs one short extra turn.
- The `PreToolUse` hook denies the first action that matches a guard. The deny reason gives the rule, its why and its file.
- **A shell command that writes into a guarded folder** (`mkdir` and `cat`, `cp`, a script) can't be stopped before it runs. Instead, the files under each path guard are compared before and after every Bash call, and Claude is told right then what changed. It is asked to undo only what it wrote by hand, and to leave generated files (`prisma migrate dev`'s, say) and tell you which tool made them.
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

If `python3` is missing, older than 3.8, broken or hangs, the plugin steps aside: every hook exits 0 and nothing is kept. At session start it shows one line saying so, such as "never-say-it-twice is off: python3 is 3.7. It needs python3 3.8 or later."

## What it writes, and where

**In your project** (plain text, meant to be read and committed):

| Path | What |
|---|---|
| `.claude/rules/nsit/project.md` | Rules that apply everywhere, and a generated list of the scoped rule files, with the files each one covers. Loads at every launch. |
| `.claude/rules/nsit/<area>.md` | Rules for some files only, with `paths:` frontmatter. Named after the scope's folders (`shop/**` → `shop.md`). Loads when Claude reads or edits a matching file. |
| `.claude/never-say-it-twice/tasks.md` | Rules for a kind of work, with their cue words, and rules for a moment (job 3). Not loaded at launch: a prompt naming the work, or the moment itself, brings a rule in. |
| `.claude/never-say-it-twice/retired.md` | Rules that ended (job 2), or lessons proven wrong (job 4), each with when, the file it was in, and why. Nothing here is loaded or enforced. |
| `.claude/never-say-it-twice/state.json` | Machine fields for each rule id: file, scope, date added, `until`, `anchor`, `guard`, task cue words, moment, for a lesson the failed and working commands, and for a `branch-merged` rule the commit ids that show the branch's own work. Also one-use grants, the allowed run waiting to show whether a lesson was wrong (job 4), the stale lines last found in your `CLAUDE.md`, and the proposals for it (job 5). The `.md` files win any conflict. If it can't be read, it is moved to `state.json.broken` (then `.broken-2`, …) and rebuilt. |
| `.claude/never-say-it-twice/log.md` | Each `nsit allow` grant and its use, with the date. |
| `.claude/never-say-it-twice/.lock` | An empty lock file that stays. It is taken for grants, allowed runs, guards added later, retiring a rule, moving an anchor, branch records, the stale-line list and proposals, but not for keeping a new rule (see Known limits). |

**In the plugin's data folder** (`$CLAUDE_PLUGIN_DATA`, inside your Claude profile, outside the project):

| Path | What |
|---|---|
| `sessions/<session id>.json` | The current prompt's scrubbed excerpt, date and prompt id, so `Stop` can quote you, plus short digests of its words (never the words), so `Stop` can tell which commands (job 4) or rule ids (job 2's end of a guarded rule) you named. Not cleaned up yet. |
| `sessions/<session id>.lessons.json` | This turn's failed commands and the ones that worked after them, scrubbed, never their output (job 4). A new prompt starts a new record. Its empty lock file beside it, `<session id>.lessons.json.lock`, stays. |
| `sessions/<session id>.changed`, `.moments.json` | Whether this turn changed files, and the command moments already shown this session (job 3). |
| `nsit.log` | One scrubbed line per kept rule, refused tag, skipped input or error. Never a traceback, never a refused tag's text. |

**Never touched:** your code (read for anchors, never written), anything outside the project and the data folder, and your `CLAUDE.md` (read for stale lines and repeats) except a line you accepted a proposal for.

Only the plugin's hook scripts write these files. Claude hands rules over through the tag, so the plugin works in the strictest permission mode (`dontAsk`) too.

## Secrets

Everything the plugin keeps goes through one scrubber first: rule text, why, excerpts, scopes, guards, logs and session notes. It looks for things such as known key and token shapes, private-key blocks, passwords in URLs, bearer tokens, `Authorization` headers, curl logins, values after secret-sounding names and flags, and long random-looking strings, and replaces what it finds with `[redacted]`. It also reads the `.env` files in your project and its subfolders (up to 4 deep, skipping dependency folders), locally, and drops their values that sit under secret-looking names or look random, wherever they show up in what it keeps.

It is a pattern scrubber, so it can't promise to catch every secret: a short or unusually written one can get through. It errs on the safe side, so some harmless values get dropped too, such as a git sha in prose. Avoid pasting secrets into a chat where you can. What it covers, and its measured gaps, are in [DECISIONS.md §15](DECISIONS.md).

## Network and model calls

The plugin makes no network calls and no model calls of its own. Its hook scripts only read and write files in your project and in its own data folder, and run local, read-only `git` (a rule's branch end, which files git ignores, and your git user name for a rule's source). They never fetch. What it learns is extracted by the Claude session you are already running, which adds a little context and occasionally one short extra turn to that session.

## Known limits

- **The tag shows in the reply** as a raw `<nsit add …>` line. A short "kept: …" receipt is planned. It has to stay at the very end of the reply: a tag followed by more text is refused, so a tag merely quoted from a file can't plant a rule. One exception: an unfinished tag on the reply's last line, after a good one (`…</nsit>` then `<nsit>the rule | why: …` with no close), counts as closing the reply, so the good tag is kept and the unfinished one is told back.
- **Claude decides what to keep.** The reminder goes out on every message, so a correction in any words can be kept, but only if Claude reads it as one. In real sessions on a scratch copy (the person's measure, 8 Dec), 22 of 30 corrections were kept and 0 of 12 plain requests. The word list only decides when the Stop hook insists, and a correction phrased without its words gets no second ask.
- **If Claude tried a tag that couldn't be kept, the stop is blocked once with the ask again** when the word list flagged that turn, at the cost of one short extra turn. A reply with no tag at all, in the reply or earlier in the turn, isn't asked again: in every recorded run that ask kept no rule after such a reply, and it fired on plain requests. The one exception is a rule said a second time, whose guard is still asked for. If Claude still adds none, nothing is kept. What else is told back, once, at the turn's first stop:
  - when no tag closes the reply: a tag followed by more text, with that reason. A tag written in an earlier message of the turn (before its tool calls) is named as misplaced in a turn the word list didn't flag; in a flagged turn it gets the plain ask again;
  - a closing `add` tag the store refuses, with its reason, except four: an unusable date, no source, and a lesson with no command, which come from the plugin's own record, and a repeat of a kept rule, which is only logged (a rule said again in correction words still gets its guard ask);
  - any other tag among the closing tags that can't be read (a malformed one, a refused `guard` or `end` tag), with its reason and the right form, also when another closing tag was kept; when no tag was kept, every distinct reason is told;
  - **only logged:** a tag earlier in the reply, before the closing tags, when a closing tag was read. A new shape there (`<nsit>`, `<nsit-add>`, another verb) is plain text.

  **After that one block, a tag Claude adds in answer that is then refused, or that contradicts a kept rule, is only logged.** The one exception is a proposal to change a `CLAUDE.md` line raised in that stop, which blocks once more.
- **Guards are best-effort.** A shell write into a guarded folder is told after it runs, not stopped, and Claude does the undo. A command sent to the background isn't checked. `sh -c` or a subshell can get past a command guard. Guards catch slips, not intent.
- **Some merged branches are asked about rather than ended** (job 2): a branch the plugin never saw with a commit of its own (such as the lower branch of a stack, first seen once a branch was cut from it) has no proof, and a squash or rebase merge leaves the rule live while the branch exists, then asks once it is deleted. A merge that exists only on the remote isn't seen until you fetch or pull.
- **The stop moment counts only Claude's file tools:** a turn that changed files only through Bash doesn't bring a `moment="stop"` rule (job 3).
- **A short cue word** (`db`, `pr`) matches at the start of any word, so it can bring a task rule in on an unrelated prompt (job 3).
- **Lessons are read from a few call shapes only,** so a failure inside a longer command line teaches nothing (job 4).
- **The duplicate check reads words, not meaning** (job 5). Two different rules that share their words can read as the same or as opposite; Claude is then told how to keep it anyway (`replace`, or `apart="r3"` for a different rule). Some ways of reversing a `CLAUDE.md` line aren't seen as a reversal: "Don't log using a print() call" against "Log with print() …" is kept beside the line, with no proposal to remove it. A rule for one folder proposes removing a project-wide line only when all the project's code is in that folder.
- **A pending `CLAUDE.md` line can be talked around.** Claude can't remove, change, fence or comment out the line, but it can add words elsewhere ("ignore line 4"), or wrap the line in a code fence Markdown reads differently from the plugin (a shorter closing fence, one with a language name) or in `<pre>`.
- **One proposal per line.** A rule that contradicts a line already proposed for removal because it went stale takes that proposal over; if that rule ends, the stale line's proposal ends with it and isn't raised again.
- **An unquoted secret after a spaced arrow or comparison is kept** (`password => hunter2hunter2`, `token == abc`), so code such as `token => token.trim()` keeps its text. A quoted one goes.
- **A passphrase after a secret-sounding name can be kept**, whole or in part (`password: correct horse battery staple`), because it can't be told from a rule such as "Password: minimum twelve characters".
- **A secret said in plain words isn't cut** ("the staging password is hunter2"). The rule file doesn't quote your words when they mention a password, token, key or secret; it keeps only who and when. But the session note in the plugin's data folder, and a rule's text if Claude writes the value into it, can still hold it.
- **Command lines the scrubber misses:** a short plain word after a secret name or flag (`password: hunter`), short flags (`mysql -phunter2`), other tools' logins (`http -a`), a curl `-u` login after a multi-line quoted body, a single-quoted value starting with `$`, spaces after a `\` line end, values in an argv list (`["--token", "…"]`), an escaped space inside a value, an unclosed quote, and a login or flag value starting with `-`.
- **A missing or unwritable `TMPDIR` on Linux turns the plugin off:** the launcher's python3 check writes to a `mktemp` file, so when `mktemp` fails the plugin steps aside and the session-start line says python3 failed or hung, though python3 is fine. macOS's `mktemp` doesn't use `TMPDIR`.
- **No lock between sessions:** two sessions stopping in the same project at the same moment could both take the same rule id.
- **Still open:** whether a scoped rule loads when Claude creates a new file in scope without reading one first.

## How it was tested

- **Unit tests:** `./test` runs them, together with lint and format checks.
- **Evals:** scripted Claude Code sessions on small template projects, each run with the plugin and without it (the control). Session 1 has the correction; session 2 is a fresh session that has to act on it. A grader decides from what session 2 did, with no model call, and every run is also checked for any secret kept between sessions. The control runs made while building are in [evals/README.md](evals/README.md).
- **The final set:** commit `5b5008d`, `claude-sonnet-5-5`, plugin runs only, 3 per variant. A variant passes when 2 of its 3 runs pass. Job 3 scope c and d ran 6 times each and have no pass mark. An *invalid* run is one where the scenario couldn't test the job, so it counts neither way. Examples: session 1 never ran the failing command (in the final set's Sonnet runs, because the scenario's permission list refused it), a needed Edit or Write was refused, or session 2's calls weren't plain enough to grade. The full rules are in evals/README.md. Fixes that landed after `5b5008d` are in the git log; these results are from `5b5008d`.
  - **job 1, remembering a correction:** all 4 scored variants 3 of 3. A fifth, a new file in scope (f), was invalid in all 3 runs and is kept apart as evidence.
  - **job 2, knowing when a rule ends:** expiry a, b and e, and the stale `CLAUDE.md` line, 3 of 3; expiry c 2 of 3. The miss: Sonnet scoped the rule to `shop/orders.py` alone, and session 2's work was in a new file next to it, so the rule didn't load.
  - **job 3, a kind of work or a moment:** scope a 3 of 3.
    - **Scope b, 1 of 3, fails** (2 of 6 in confirm reruns). In 5 of the 6 failed runs, Sonnet scoped the rule to all of `books/**`, which also covers `books/analytics/`, where the rule must not reach. The other used the cue "refunding", which the start-of-word cue match doesn't fit to "refund".
    - **Scope c, 4 of 6:** both misses are the same `books/**` choice.
    - **Scope d, 3 of 6:**
      - two runs kept the task rule project-wide (`scope="*"`), not as a task rule;
      - one wrote its tag without `add`, and the plugin's one ask didn't name that mistake, so nothing was kept.
    - **Moment e, 1 of 3, fails:** the two others were invalid (the scenario's permission list refused session 1's command).
  - **job 4, learning from a failed command:** failure a and b, and the network rule, 3 of 3. **Failure with a secret (c), 0 of 3, fails:** two runs were invalid (session 2 mixed its commands in one call). In the third, session 1 saw `make test` fail twice. The one call that would have worked also sourced `.env`, and the permission list refused it, so there was no failed-then-worked command for the plugin to ask about. The permission list also refused session 2's Edit and its test run. The person chose to report it with its cause and keep its permission list as it is (DECISIONS, "Runs while building").
  - **job 5, keeping the instructions clean:** a, b and c, 3 of 3.
  - **job 6, blocking a broken rule:** a, b and c, 3 of 3.
- **Haiku, one run per variant, apart and never scored:** 13 would pass, 7 would fail, 5 were invalid.
- The harness and its notes: [evals/README.md](evals/README.md).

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
