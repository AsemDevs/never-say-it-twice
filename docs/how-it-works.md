# How it works, in detail

What the plugin does for each job, step by step, then every file it writes and the full detail on secrets and local calls. The overview is in the [README](../README.md); every design decision, with who made it and why, is in [DECISIONS.md](../DECISIONS.md).

## Remembering a correction (job 1)

1. **You say something.** On every message, the `UserPromptSubmit` hook adds a short reminder asking Claude to close its reply with a tag if the message corrects how work is done or states a lasting preference, and to add none for a plain request. It also saves a short, scrubbed excerpt of what you said. A word list (*no, don't, instead, always, never, because, from now on* and similar) marks the messages that sound like a correction; in those turns the `Stop` hook asks again when a tag was tried and not kept, or when no tag came in a turn where Claude's file tools changed files, and asks for a guard when you said a kept rule again.
2. **Claude decides.** If the remark is worth keeping, it ends its reply with a tag such as:

   ```
   <nsit add scope="shop/**">Use gateway.dispatch for API calls, not the http helpers | why: the http helpers skip the auth refresh</nsit>
   ```

   A one-off ("just for this task") gets no tag. The tag shows in the reply as a raw line, and it has to close the reply: a tag followed by more text isn't kept, so one only quoted earlier in a reply plants nothing. A tag that can't be read or kept is mostly told back once, with its reason; the exceptions are in DECISIONS.
3. **The `Stop` hook writes the rule.** It checks the fields and scrubs secrets. It refuses a rule that repeats a kept one or a line of your `CLAUDE.md` (job 5), and puts the rule in the file for its scope. The source (your words, your name and the date) comes from the saved excerpt and the project's git user name (`git config user.name`, or "you" when there is none), never from Claude.
4. **Next session, Claude Code loads it by itself.** A scoped rule file loads when Claude reads or edits a matching file. `project.md` loads at every launch and lists each scoped rule file, so Claude reads the right one before working on those files.

The `<!-- nsit:r1 -->` id is hidden when the file loads, so it costs no context.

**The short extra turn.** When the `Stop` hook needs something from Claude, such as a tag it tried that wasn't kept, a guard for a rule you said again, or the pair after a failed then working command, it holds the stop and Claude answers in one short extra turn; Claude Code labels that pause "Stop hook reported a problem", and it is not an error.

## Knowing when a rule ends (job 2)

- **How long a rule lasts.** When your words say how long something holds, the reminder also asks for:
  - `until="…"`. The plugin can check five forms: `date:2026-12-31`, `branch-merged:NAME`, `branch-gone:NAME`, `path-exists:PATH` and `path-gone:PATH`. Anything else is kept in your own words;
  - `anchor="path/of/file::exact text"` when the rule holds only while some code is there.

  Both are checked as the rule is kept: an anchor that isn't there now, or an end that has already come, is left off.
- **At each session start,** every rule with an `until` or an anchor is checked:
  - **Retired:** a rule moves to `retired.md` when its end has come, or when its anchored text is in no code file any more. The search skips docs (`.md`, `.rst` and the like), `.claude/`, secret files, symlinks, `node_modules` and virtualenvs. So text left only in a README counts as gone, unless the README is the anchor's own file. Its guard goes with it, and Claude is told it no longer applies.
  - **Moved:** the anchor follows its text to its new file, and a `paths:` scope that covered the old file takes in the new one (the README's [Extensions](../README.md#extensions), "A rule follows moved code").
  - **Asked:** an end the plugin can't check (your own words, or a merge it can't tell) is put to Claude at each session start, with the rule's id. Claude ends it only if it has happened.
  - **Left alone:** when the plugin can't tell (no git, a slow repository, a project too big to search in time), nothing changes.
- **A merged branch** (`branch-merged:NAME`) ends its rule by itself once main holds the branch's own work, by a fast-forward or a merge commit, even after the branch is deleted. Main is local or remote-tracking `main` or `master`, or a remote's default branch, never what is checked out. The reason names the branch it was merged into.
  - The proof is a commit only the branch reached. The plugin records it in `state.json` whenever it sees the branch outside main: at each session start and each time the `Stop` hook runs. A branch with no commits of its own never counts as merged.
  - It is asked about instead when the plugin can't tell: no main to check, a branch gone with no proof in main, a tip that moved into main unseen, or no record.
- **After an edit** of a file a rule is anchored on, the anchor is checked again. Text that moved is followed at once. Text that is gone brings one line of context, and the rule ends at the next session start, since the code may only be on its way somewhere else.
- **When you say a rule no longer applies,** Claude ends it with `<nsit end="r3"></nsit>`, and it moves to `retired.md` with your words as why. A guarded rule ends this way only when your message names its id, so Claude can't lift a guard on its own word. The id counts written as one: `r3` on its own in lower case, as the plugin shows it, in backticks, or after "rule"; "Cloudflare R3" or "R3 can go" names no rule. If Claude tries without the id, it is told to say the rule is still in force and to ask you to confirm with the id ("end r3").
- **Stale lines in your own `CLAUDE.md`** (or `.claude/CLAUDE.md`) are checked at session start. Only paths and commands in backticks are read: a file path, `./script`, `python3 tools/x.py`, `npm run X` against `package.json`, and `make X` against the Makefile.
  - Each one that is certainly stale is named to Claude, up to 10 per session, with what's wrong and where the file is now when it moved. Claude is told not to rely on that part of the line.
  - Where it is now: the one file of the same name elsewhere, or else where your git history shows the file or its folder was renamed to (`Docs/feat-blog` → `Docs/blog`). It counts only a file renamed whose path wasn't used again, or a folder that moved whole into a new place. The history is read once per session start, from the newest 500 commits that hold a rename.
  - Anything the plugin isn't sure about stays silent.
  - Each one also becomes a proposal (job 5), never an edit on its own. One that moved gets "replace the old name with the new one", when the stale text is on its line exactly once and the scrubber wouldn't change either name. A file or command that's gone, with nothing found in its place, gets "remove this line". When the line also names other things, the proposal says so, and tells you to `reject` it and ask Claude to rewrite the line instead. A proposal you rejected isn't raised again.
- **Limits of the checks:** git runs locally and read-only and never fetches. The session-start checks share one walk of the project and its 5-second budget, and each git call has 2. The time budget is the walk's only limit. When it runs out, the checks that need every file are skipped, and the log says so.

## Rules for a kind of work, or a moment (job 3)

- **A rule for some files** gets a `scope` glob and lands in that area's rule file, which loads only for matching files. A folder name may hold a space (`Assets/My Scripts/**`).
- **A rule for a kind of work** wherever it happens ("whenever you add a migration") gets `task="add migration, schema change"` in place of a scope: a few cue words.
  - It is kept in `.claude/never-say-it-twice/tasks.md`, which nothing loads at launch.
  - When a prompt holds one of its cue words, or a form of one ("refunding" for "refund"), at the start of a word, in any case, the rule comes in as one line of context.
  - `project.md` lists each kind of work and the file it's in, never the rule itself.
- **A rule for a moment** gets `moment=` in place of a scope and is kept in `tasks.md` too. `moment="start"` shows it at every session start. `moment="stop"` blocks once a turn that changed files, so Claude does it before finishing. `moment="Bash(git push*)"` denies the first matching command in a session once, with the rule. The stop moment counts only Claude's file tools, so a turn that changed files only through Bash doesn't bring it.
- **An ask when a folder scope is wider than the work.** Claude may keep a folder rule (`books/**`) while every file the session changed sits in some of that folder's subfolders and others go untouched. Then the `Stop` hook asks once whether to narrow it, to make it a rule for a kind of work if your words name one, or to keep the whole folder. The answer is a `replace` of the rule, or one line.

## Learning from a failed command (job 4)

1. **A Bash command fails.** The plugin notes it for this turn, scrubbed. If the turn ends with no tag, and the Stop hook didn't already ask about it, it is kept for your next turn in the same session too, and no further. It skips an interrupted command, and a failure whose error reads as the network's fault (DNS, timeouts, refused connections, 5xx). It reads the error text only for that check, and never keeps it.
2. **A different command then works, in the same turn or the next.** The next turn counts whatever you answered, so a plain yes to "do you want me to run `npm test` instead?" counts too. One line of context asks Claude whether the second does the job the first was meant to do. If it does, Claude ends its reply with a tag naming both. A typo, or code Claude then fixed, gets no tag. If the first command didn't run at all (a missing npm script, a command not found) and the reply ends with no tag, the Stop hook asks once, naming both commands (never their output), and Claude either tags the lesson or says in one line why there is none.
3. **The Stop hook decides from its own record,** never from Claude's words. The rule is a lesson when its text names a command that failed this turn (or in the last one, as above) and one that worked after it. It is not a lesson when your message forbids something (then it's your rule), or when your message names both commands. A lesson:
   - takes the failure as its source: `learned from a failure: \`make test\` failed, \`make check\` worked (2026-12-07)`;
   - gets a guard built from the command that failed (`Bash(make test *)`), never the one in the tag.
4. **From then on, the failing command is blocked** (later turns of the same session too), and the deny names the one that worked: "run `make check` instead". If you let it through once with `nsit allow r4` and it then works, run on its own, the lesson has proven wrong and moves to `retired.md`.

What a call ran, and whether it worked, is read only from a few common shapes, such as one plain command (`make test`), `make test; echo "exit=$?"`, or `cat tools/run_tests.py; make test 2>&1 | tail -40`. A command piped into `head` or `grep`, or followed by `;` and a look such as `grep -A15 '"scripts"' package.json`, counts as failed when its output shows it didn't run, such as `npm error Missing script` or `command not found`, and never as worked. Setup parts before the command, `cd <dir>` and `export NAME=value` joined by `&&` or `;` (`cd app && export PATH=/x/bin:$PATH; npm run test:unit 2>&1 | tail -15`), are skipped and the command after them is read. A failure after them counts only when the output shows it as the command's own and no setup part printed an error. When a `cd` was skipped, the lesson says which folder each command ran in: its source line reads "`npm run test:unit` failed in `app`, `npm test` worked in `app`", and the next session's block says to run `npm test` in `app`. The guard stays the bare failed command, so it blocks it in any folder (`tests/test_plugin_lesson_folder.py`). A plain failing call after them, such as `cd svc && make test`, is read from the failure's error text, which holds its output (`tests/test_plugin_tail_failures.py`). So a lesson isn't learned from every call: `pytest || true` or a `for` loop teaches nothing. The exact shapes are pinned by the tests in `tests/test_plugin_lessons.py`, `tests/test_plugin_pipe_failure.py`, `tests/test_plugin_next_turn_lesson.py` and `tests/test_plugin_setup_parts.py`.

## Keeping the instructions clean (job 5)

- **No rule twice.** A new rule is compared with the kept rules for the same files, and with the lines of your `CLAUDE.md`, by word overlap. The same rule in other words is refused, naming the rule or line it repeats. A rule that reverses a kept one is refused with the way to change it: `<nsit replace="r3" scope="…">the new rule | why: …</nsit>` keeps the new rule and retires r3.
- **Caps.** A rule is at most two lines. An area file holds 12 rules, `project.md` 10, the whole store 60. When a file is full, Claude is asked to merge or replace.
- **Your `CLAUDE.md` changes only with your yes.** When a rule reverses one of its lines, and the rule's scope covers the whole project's code, the rule is kept and the plugin proposes removing the line. Claude shows the proposal; a short `yes` as your very next prompt applies it, or type `accept 2` or `reject 2` at any time. Accepting removes the line and keeps the rule. Rejecting keeps the line and retires the rule. Until then, after the turn that raised it, Claude can't edit that line itself, and every new session lists what is pending.
- **Said twice, guarded.** When you say a kept rule again, Claude is asked to give it a guard. For a rule about how code is written, that guard blocks only edits that add the text the rule rules out: `guard="Edit(shop/**)" check="print("`.

## Blocking a broken rule (job 6)

- When a rule forbids running a command or changing certain files, Claude adds a guard to the tag: `guard="Bash(npm test *)"` or `guard="Edit(shop/platform/**)"`. When your words forbid running a command or changing files and a rule kept that turn names one but has no guard, the `Stop` hook asks once for one, or for a line saying it needs none.
- The `PreToolUse` hook denies the first action that matches a guard. The deny reason gives the rule, its why and its file, and how to let one use through (`nsit allow`).
- **A shell command that writes into a guarded folder:** the command is read before it runs, and a plain write that names the folder (`mkdir`, `cat >` with a here-document, `rm`, `mv`, `cp` to it, `sed -i`, `tee`) is refused like an edit, with the same `nsit allow` line. A read never is: `cat`, `grep`, `ls`, a copy out of the folder, a commit. Anything it can't read (a script, `sh -c`, a generator like `prisma migrate dev`) still runs, and the files under each path guard without a `check` are compared before and after every Bash call, so Claude is usually told right then what changed (the gaps, such as an empty folder or a command sent to the background, are in DECISIONS, "Slice 2: job 6", "Guards"). It is asked to undo only what it wrote by hand, and to leave generated files and tell you which tool made them.
- **The plugin's own files are protected.** Claude's file tools can't change `.claude/rules/nsit/` or `.claude/never-say-it-twice/`, and neither can a Bash command that names those folders or a folder holding them (`.claude`, `.claude/rules`), apart from plain reads (`cat`, `ls`, `grep`, `test`, a `find` that changes nothing and the like) and git commands that leave the files alone (`git add`, `commit`, `diff`, …, but not `--output`). Each part of a joined command is judged by itself, so `git add .claude/rules/nsit && git commit -m "…"` and `cat <rule> | head` work. So you can still commit your rules; a commit message built with `$(…)` goes in a command of its own.

## Seeing what it kept

Type `/nsit-rules` (or `/never-say-it-twice:nsit-rules`) and Claude shows every kept rule as one table: the rule, why, who said it, when, where it applies, when it ends and what it blocks, with the files they're kept in under it. Retired rules aren't listed. Only you can start it: Claude never picks it on its own.

- **It only reads.** The plugin keeps no rule in that turn, and Claude is told to change no file and may only read the rule files.
- **Words after it do nothing in the plugin.** `/nsit-rules yes` applies no proposal, and a line such as `nsit allow r3` or a correction after it isn't read. Claude still sees those words and is told to ignore them. Type them on their own.
- **It still counts as a prompt.** As any prompt does, it closes an open proposal (job 5), with nothing applied. To apply one after the table, type `accept N`.

## What it writes, in full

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

**In the plugin's data folder** (`$CLAUDE_PLUGIN_DATA`, inside your Claude profile, outside the project). At each session start, the notes in `sessions/` of a session untouched for 7 days are removed, except the starting session's own. `nsit.log` is not cleaned up.

| Path | What |
|---|---|
| `sessions/<session id>.json` | The current prompt's scrubbed excerpt, date and id, so `Stop` can quote you, and whether the prompt mentions a password, token, key or secret. When it does, no excerpt is kept, only "[not quoted: it mentions a secret]". Also short digests of its words (never the words), so `Stop` can tell which commands or rule ids you named; for a prompt that mentions a secret they are taken after the secret is cut out. |
| `sessions/<session id>.lessons.json` | This turn's failed commands and the ones that worked after them, scrubbed, never their output, with the last turn's failures still open when it ended with no tag. Its empty lock file, `<session id>.lessons.json.lock`, stays. |
| `sessions/<session id>.changed` | Present when this turn changed files through Claude's file tools (the stop moment). Removed at the next prompt. |
| `sessions/<session id>.moments.json` | The command moments already shown this session. |
| `sessions/<session id>.touched.json` | The project files Claude's file tools changed this session, outside `.claude/`, at most 500. A path the scrubber would change is kept as `?`. Used by the ask when a rule's scope is wider than the work. |
| `sessions/<session id>.shell-<call id>.json` | Before a Bash call, the size and times of each file under a path guard, with a digest standing for each name (never the name). Removed after the call, or at the next prompt when the call never finished. |
| `nsit.log` | One scrubbed line per kept rule, refused tag, skipped input or error. Never a traceback, never a refused tag's text. |

## Secrets and local calls, in full

Every text the plugin keeps goes through one scrubber first: rule text, why, your quoted words, scopes, guards, logs and session notes. The session note's digests of your words are made from the words as you typed them, or from the scrubbed text when they mention a secret, 12 hex characters each. It replaces with `[redacted]` known key and token shapes, private-key blocks, passwords in URLs, bearer tokens, `Authorization` headers, curl logins, values after secret-sounding names and flags, and long random-looking strings. It also reads the `.env` files in your project and its subfolders (up to 4 deep, skipping dependency folders), locally. Every value in them, whatever its name, is dropped wherever it shows up, except one too short or common to be a secret: under 4 characters, a number of up to 5 digits, a yes/no word, a loopback URL such as `http://localhost:3000`, or a common setting word such as `production`, `debug` or `mysql`. A common setting word still goes under a secret-looking name (`DB_PASSWORD=mysql`). Some harmless values go too, such as a git sha in prose.

The hook scripts only read and write files in your project, in the plugin's data folder and in one temp file for the python3 check, read the session's transcript, and run local, read-only `git`: a rule's branch end, which files git ignores, and your git user name for a rule's source. They never fetch.
