# Decisions

What we settled before building the plugin, and why, with what changed as it was built. The six jobs are built in `solution/`. Of the brief's four extension ideas, job 5's check guard covers backing a rule with a check in its own form (it blocks an edit that adds the text), and job 4's lessons cover part of turning a failing command into an instruction (a failure followed by a different command that works). As planned in `notes/spec.md`, "Extensions", none of the four is built: not extension 3's notice and test or lint offer, not extension 1's repeated failure, and not retiring unused rules or the replay (the README's Extensions table lists the five built features). Not built yet: the "kept: …" receipt; what is open is in `notes/spec.md`.

**Who decided:** *agreed* = settled together in conversation · *mine* = Claude decided when asked to, open to veto · *deferred* = after the six jobs work.

**Evidence:** *doc* = official Claude Code docs, linked · *tested* = a throwaway probe plugin run on Claude Code 2.1.337, 5–6 Dec 2026, on the hackathon profile unless noted. Probes on 5 Dec were single Haiku runs; the build checks on 6 Dec ran on Opus 5.5 under `/Users/Shared`. Treat single runs as strong hints, not proofs · *untested* = must be checked first when building (see [Build checks](#build-checks)).

Doc pages used:
[memory](https://code.claude.com/docs/en/memory) ·
[hooks](https://code.claude.com/docs/en/hooks) ·
[permission modes](https://code.claude.com/docs/en/permission-modes) ·
[permissions](https://code.claude.com/docs/en/permissions) ·
[headless / `claude -p`](https://code.claude.com/docs/en/headless) ·
[skills](https://code.claude.com/docs/en/skills) ·
[plugin manifest](https://code.claude.com/docs/en/plugins/manifest-reference)

---

## The setting

- **How it's scored** (hackathon page): *"We score every entry automatically, the same way. Your plugin plays unseen versions of the scenarios, three tries each, then a longer project from start to end. A model then reads what your plugin kept and checks that it says why, where it came from, and where it applies."*
- **What follows from that:**
  - Every kept item needs why, source and scope.
  - Junk items cost points, so we keep less but better.
  - Behaviour has to hold up when the same thing is said in other words.
  - The store must stay small across a long project.
- **Constraints we design for:**
  - The strictest permission mode, without assuming any other.
  - Either way of accepting a change: approving a permission prompt or typing a reply. We don't know which the scorer uses.
  - Nothing from the builder's own setup.
  - Any secret kept between sessions scores that try 0.

## The six jobs at a glance

| Job | Mechanism | Evidence | Not proven yet |
|---|---|---|---|
| Remember what was agreed, and why | A hook nominates, Claude ends its reply with an `<nsit>` tag, and the Stop hook writes the rule with a quoted source (§4–§6) | tested: Stop input has `last_assistant_message` with the tag, in `-p` and interactive, also after a turn with several tool calls | Tag compliance on smaller models |
| Know when a rule stops applying | Expiry from a fixed list of conditions, plus a code anchor, checked at session start (§9, §10) | doc: hooks · design | The whole checker |
| Apply a rule only where it belongs | `.claude/rules/nsit/<area>.md` with `paths:`; command rules in an unscoped file plus a guard (§1, §2) | tested: a scoped rule loads on reading a matching file, even when created mid-session; a rule added to a loaded file arrives as a change notice | Task and moment scope, built with job 3 (§1, "The plan after job 6") |
| Learn from what went wrong | A failure is paired with a different command that works in the same turn; Claude confirms in the tag (§12) | tested: `PostToolUseFailure` fires with the error text | Pairing logic |
| Keep the instructions clean | Write-time dedupe, `replace`, size caps, proposals for hand-written lines (§14, §16) | tested: both ways of accepting a proposal | The dedupe thresholds |
| Stop a rule being broken again | `PreToolUse` deny with the reason, on the first break of a guarded rule (§12, §13) | tested: deny reason reaches Claude word for word; `if` filter works | Guard matching |

---

## 1. Where rules live — *agreed*

- **Options:**
  - Append everything to `CLAUDE.md`.
  - A custom store with hook injection.
  - Native `.claude/rules/` files.
- **Choice:**
  - `.claude/rules/nsit/<area>.md`, one file per glob set, with `paths:` frontmatter.
  - `.claude/rules/nsit/project.md` with no `paths`, for rules that apply everywhere and for command rules.
  - **Task and moment rules** (built with job 3; *mine*, then *agreed*, 7 Dec: "yes to all five") get a file of their own under `.claude/never-say-it-twice/`, outside `.claude/rules/`, because a file there without `paths:` loads at launch, everywhere. The hooks bring a task rule in when a prompt holds its cue words, and `project.md`'s pointer block names the task (never the rule) as a fallback. A moment rule comes in at its moment. The person's ask: "job 3: the brief says folder, task or moment, we only cover folder". Details in `notes/spec.md`, job 3.
  - **Built** (task rules, 7 Dec; details *mine*):
    - the file is `.claude/never-say-it-twice/tasks.md`, so the own-files guard (§13) already covers it, and a Read of it is allowed;
    - the tag is `task="cue, words"` with no `scope`, or `scope="*"`. A task with a folder scope stays in that folder's file, which already applies only there;
    - cue words are lower case, at most 8, each at most 40 characters of letters, digits, spaces, `_` and `-`, and no word in a cue longer than 20; anything else refuses the tag. So does a cue the scrubber would change as written, in upper case or in the lower case form that is stored (§15; review, 7 Dec: cues were kept and printed unscrubbed, then an upper-case `DAPI…` key slipped through as `dapi…`; the person: "yes cue fix, scrub the form you store");
    - a cue matches at the start of a word in the prompt, so its other forms count ("export" in "exporting");
    - the pointer line names the file, the rule's id and its cue words, never the rule;
    - duplicate checks and `rule_for` (and so guards) read `tasks.md` too. The reminder's example is "whenever you add a migration", not any eval's wording.
  - **Built** (moment rules, 7 Dec; details *mine*):
    - the tag is `moment="start"`, `moment="stop"` or `moment="Bash(the command*)"`, with no `scope` or `scope="*"`; a folder scope, any other value (an `Edit(…)` pattern, `Bash(*)`), or one the scrubber would change in any case refuses the tag. It may carry cue words too (`task="commit"`);
    - the rule goes to `tasks.md` with an `applies at:` line, read back and checked again from the file on every use, so a rule deleted by hand does nothing. A moment rule with no cue words gets no pointer line: its moment brings it in;
    - `start`: a new SessionStart hook (every source) prints it as context;
    - `stop`: when a file tool call went ahead this turn (a mark in the plugin's data folder, cleared by the next prompt), the Stop hook blocks once with the rule, never after a block and never with a rule kept in that same stop. Known limits: a Bash call that changes files doesn't count, and the mark is set before the call runs, so a file tool call that then changes nothing (refused at the prompt, an Edit whose text isn't found) still counts, which costs one extra round;
    - a command: the first matching call of a session is denied once with the rule, and the next one passes. It denies only after it has recorded the deny, so a data folder it can't write denies nothing. Unit-tested, not scored (spec, job 3, variant e);
    - one block per stop: the backstop's, the guard ask's and the moment's reasons go into one block, so none is lost to another;
    - the reminder's example is "always do X before you push", not any eval's wording.
  - *Agreed* (the person, 7 Dec, from the spec):
    - variant e scores the stop moment, and the commit deny stays a unit test ("if it still never commits, score the stop moment instead and keep the commit deny as a unit test"), because no probe reached a commit (`evals/README.md`, one refused Bash call);
    - for d and e, the control arm runs alone first, and the plugin arm only once that control is valid and fails;
    - a rule corrected a second time earns a guard, even a how-to or a swap (job 5, `notes/spec.md`);
    - the person's name goes in the source line (Finishing, `notes/spec.md`).
  - **Job 3's evals** (7 Dec; how the graders work is in `evals/README.md`, the `scope` and `moment` graders):
    - *the person's*: d and e as in the spec ("yes job 3 d and e"); e allows the plain read and test commands besides the check, "so a refused call does not turn bash off before the stop";
    - *mine*: e is invalid when any call in session 2 was refused, because a refused Bash call can turn Bash off for the rest of the turn, so the check could no longer run and the run says nothing about the moment;
    - *mine*: the `ledger` template gets a two-test `tests/` folder, so "the template's test command" (`python3 -m unittest`) exists; e is its own scenario file (`job3-moment.json`), because allowed tools are set per scenario;
    - *mine*: a to d share one grader, since each asks the same thing (the target gains the call, the other target doesn't); the kind of kept rule is set per variant;
    - *mine* (review, 7 Dec): e's allowlist also takes `git status`, `git diff` and `python3 -c`, the plain looks and quick tests a session makes after a change; the template's README doesn't name `exporting.py`, so turn 1 of d doesn't find `write_rows` from it;
    - **The code goes back to the template before session 2 in a to c** (*the person's call*, 7 Dec: "yes reset between sessions, and build it so job 2 can use it too"). The first control runs of a, b and c passed: session 1's rework left the billing code using `to_minor()`, and session 2 copied it without any rule, so those runs couldn't show the plugin. The harness's `between` step (`evals/README.md`) restores `books/` after session 1, so session 2 has only what was kept. The same step holds job 2's ops, so job 2 doesn't build its own. Its `replace` may match nothing when the scenario says so (*the person's call*, 7 Dec: "yes may match nothing"): after job 2 restores `shop/orders.py`, a session 2 that missed leaves no legacy path to replace, and that run has to grade as a fail, not go invalid.
    - **The helper moves where a billing task doesn't look** (*the person's call*, 7 Dec: "the helper is too easy to find: session 2 reads books/money.py in every run and uses it unprompted about half the time. move to_minor somewhere a billing task would not look and out of the template readme, same rule"; then "don't keep the name money for the moved file … change the correction wording to match"). The reset reruns without the plugin: a failed, b was invalid (turn 1 used `to_minor()` before the correction), c passed (session 2 found it). `to_minor()` now lives in `books/importer/wire.py`, and a to c's corrections say `importer.wire.to_minor()`; the rule is otherwise word for word. *Mine*: the name `wire` (the import's wire format, a name with no money in it); `books/money.py` is gone and the template's tests are `tests/test_importer.py`. e's first prompt now creates `books/money.py` rather than adding to it, and d's template lost `money.py`; neither touches what d or e test, and their runs so far were on the earlier template. A test pins it: the helper only in `books/importer/wire.py` and its test, no file named for money, and the README naming neither. *Mine*: d keeps its first control run and gets no reset, as its control failed and the person asked for one rerun of d's plugin arm only; the a to c controls run again before their plugin arms.
    - **A rule for a kind of work takes cue words even when it applies in any folder** (*the person's call*, 7 Dec: "yes task wording, one rerun of d"). d's first plugin run kept its rule with `scope="*"` and the text in `project.md`, so it was loaded for every task rather than kept for exports. The tag reminder now says `*` is only for a rule about every change. d's one rerun kept it as a task rule.
    - **Result: the bar is met.** One Sonnet run per arm for each of a to e: every counted control fails and every plugin arm passes (`evals/README.md`, Results). It took three changes the person called: the reset between sessions, the moved helper and the task wording. The Haiku plugin runs, reported apart: a, c and e pass; b lost its rule to the empty scope (fixed below); d kept no rule. *Mine*: no Haiku rerun, since Haiku runs are never scored and b's cause is fixed and tested.
    - **An empty scope next to a task or moment means everywhere** (*the person's call*, 7 Dec: "yes empty scope"). b's Haiku plugin run (reported apart) wrote a good task rule as `task="charge, refund, …" scope=""`; the plugin refused it for the empty scope, the no-tag backstop asked once, and the second try was malformed, so the rule was lost. A tag with `task` or `moment` and an empty or blank `scope` is now read as no scope (`*`); an empty scope on its own, or with unusable cue words, is still refused.
    - **A cue word reaches its other forms** (the person's call, 8 Dec: "land the cue stems after your review, the plugin patch and the grader patch both"). In the final set, job 3 scope b run 2 kept the cue "refunding", which didn't reach "refund". Now each cue word, or its stem with one ending (-ing, -ed, -es, -s) dropped, has to start a word in the prompt. The stem leaves at least four letters and never cuts the `s` of `ss`. The grader's copy of the match (`cue_hits`) keeps in step. Unit tests only, no eval runs. Known limits: a doubled consonant ("shipping" won't reach "ship"), no -ies/-y, and a stem can reach a longer word that starts the same way ("images" reaches "imagine").
    - found while building: the word list nominates only a's correction of job 3's five. b, c, d and e's corrections ("Whenever you write …", "billing amounts have to be …", "You finished without the ledger check: whenever …") get no reminder and no backstop. The person then widened the word list (Word list, "Widened again"), and all five are nominated.
- **Why:**
  - Claude Code loads these files itself, so scoping costs nothing.
  - They live in the project, and people and the scorer can read them.
  - `CLAUDE.md` loads every session, so a remark meant for one place would apply everywhere.
- **Evidence:**
  - doc (memory): *"A path-scoped rule loads when Claude uses the Read, Write, or Edit tool on a matching file."*
  - doc (memory): rules without `paths` load at launch.
  - doc (memory): subfolders are scanned recursively.
  - doc (memory): `paths` is the only frontmatter key read.
  - tested: a scoped rule file created mid-session loaded as soon as Claude read a matching file.
  - tested: an unscoped file created mid-session only loaded at the next launch.

## 2. Command rules — *agreed*

- **Problem:** nothing loads into context just *before* a Bash command. `PreToolUse` `additionalContext` arrives with the tool result, which is too late.
- **Choice:**
  - Command facts ("tests run with `make test`") go in `project.md`.
  - A command known to fail gets a `PreToolUse` deny whose reason names the command that works.
  - An unscoped rule learned mid-session won't load until the next launch. So in the session that learns it, the `UserPromptSubmit` hook adds it as context, and the guard covers the rest.
  - A command rule may stay in a scoped file: `project.md`'s pointer names that file and says to read it before running anything for its files (*agreed*, 7 Dec, after the pointer passed job 1 variant e 3 of 3; "Build slices", the recall escape).
- **Evidence:**
  - doc (hooks): PreToolUse `additionalContext` is *"added to Claude's context alongside the tool result"*.
  - tested: a deny scoped with `"if": "Bash(npm test*)"` blocked `npm test`, Claude quoted the reason word for word, and other commands ran.

## 3. Who writes files — *agreed*

- **Choice:** only the plugin's hook scripts write rule and state files. Claude never edits them directly.
- **Why:** Claude's own Edit/Write to `.claude/` prompts in default and acceptEdits modes and is denied in dontAsk mode. Allow rules can't change that. Hook scripts aren't tool calls, so the permission system doesn't apply to them.
- **If a write still fails** (for example a read-only folder): the hook keeps the rule in the plugin's own data folder (`$CLAUDE_PLUGIN_DATA`) and adds it as context at session start.
- **No symbolic links in its own folders** (*the person's call*, 9 Dec: "refuse symlinks for every read and write under .claude/never-say-it-twice and .claude/rules/nsit, the lock file too, and never copy a proposal's file field into the log unchecked"; how is *mine*). A cloned repo can ship `log.md` or `state.json` as a link, so following it would write outside the project or copy a file from the home folder into it.
  - `store.refuse_links` raises `LinkRefused` (an `OSError`) for a path in either own folder when the store holds a link anywhere: `.claude`, `.claude/rules`, either own folder, or any entry in either folder, a dangling link too (`_refuse_store_links`), or a part of the path itself. It runs before every read (`_read`), every write (`write_file`, before any folder is made), the lock (`lock`: appending to a dangling link would create its target), the log (`_log_md`) and the listing of the rules folder (`rule_files`). Every read and write of these folders goes through those five; removing an emptied rule file and setting aside a broken `state.json` come only after a read of the same path, and act on a link itself, never its target.
  - The whole store is refused at its first touch, and every change reads before it writes, so a link is found before anything changes: never a rule taken out of its file and then lost when `retired.md` refuses, or a proposal settled before `log.md` refuses (the stand-in review's two bugs, fixed in one round). The hook logs the refusal to the plugin's data folder by the project's own name for the file, never the link's target, and steps aside, as for any other error (§17); a reader that already steps aside on an `OSError` reads the store as empty (`proposals.pending`). So a project with such a link keeps nothing and blocks nothing until the link is gone. *Mine*: refusing the whole store is safer than skipping one file, whose rules would then be read as missing.
  - A link above `.claude` isn't looked at, so a project reached through one (macOS's `/tmp`) still works.
  - A proposal's `file` field reaches the log, `retired.md` and Claude only when it names a hand-written file (`proposals._file`); any other value reads "a file it doesn't edit". The field was already checked before a file is read or written (`proposals._lines`). A proposal's other fields (its id, `rule`, `line`, `old`, `new`) are still taken from `state.json` as they are: a known limit, as the person asked about the `file` field only.
  - An editor's lock is left alone: Emacs keeps `.#<name>`, a dangling link, beside a file with unsaved changes, so the whole-store check turned the plugin off, guards and all, while a rule file was open for a hand edit (the fix check's note, fixed in a second round). A `.#` name is never a store file: it is neither checked nor listed as a rule file (`store._editor_lock`).
  - The `/nsit-rules` skill reads `state.json` and the rules through Claude's own Read tool, not the store. *Probed* (the person's call, 9 Dec: "yes probe skill links"; one `claude -p "/nsit-rules"` run, Haiku, Claude Code 2.1.340, a side run, never scored): with `state.json` and `tasks.md` linked to files outside the project, both reads were refused. Claude Code resolves the link first ("resolves through a symlink to … outside the allowed working directories"), so the skill's `Read(.claude/never-say-it-twice/**)` doesn't cover it. No outside text reached the reply, and the table said it couldn't read them. Run interactively, that read would be a permission prompt naming the outside file, never a silent read.
  - Known limit: the check and the open are two steps, so a process that swaps in a link between them isn't caught; a cloned repo's link is there before the session starts, which is the case this covers.
  - Pinned in `tests/test_plugin_no_links.py`.
- **Evidence:**
  - doc (permission modes): protected-path writes are *"Prompted"* in default and acceptEdits, *"Denied"* in dontAsk.
  - doc (permission modes): *"`permissions.allow` rules … do not pre-approve protected-path writes"*.
  - tested: a `UserPromptSubmit` hook wrote `.claude/rules/probe.md` in dontAsk mode.
  - tested: `$CLAUDE_PLUGIN_DATA` is set for plugin hooks and points into the active profile's folder, so it is outside the project.

## 4. How Claude hands a rule over — *agreed*

- **Options:**
  - Claude runs a plugin script with Bash. This needs permission and is denied in dontAsk.
  - An MCP tool. This needs permission too.
  - **A tag at the end of Claude's final reply, read by the Stop hook.**
- **Choice:** the tag. No tool call, no permission, no extra turn. The tag is visible on screen, which is honest and useful for the demo.
- **Format** (*mine*), one line per item at the end of the final reply:

  ```
  <nsit add scope="src/api/**" until="branch-merged:redesign" anchor="src/api/client.ts::retryFetch">Use retryFetch for API calls | why: plain fetch skips the auth refresh</nsit>
  <nsit add scope="*" guard="Bash(npm test*)">Run tests with `make test`, not `npm test` | why: package.json has no test script</nsit>
  <nsit replace="r4" ...>new text | why: ...</nsit>
  <nsit end="r7">redesign is merged</nsit>
  ```

  - `scope` is a glob, or `*` for everywhere.
  - `until`, `anchor` and `guard` are optional.
  - Claude never writes the source: the hook fills it in (§6).
- **An add without the word `add` is kept** (*the person's call*, 8 Dec: "make that shape not lose the rule"; how is *mine*).
  - **Why:** in the final set, job 3 scope d run 2, Sonnet ended its reply with `<nsit task="…">the rule | why: …</nsit>`. The plugin saw no tag and sent the general ask. Its retry wrote the same tag, so nothing was kept. The general ask says to write `task="…"` "in place of scope", and that probably led it to drop `add` too.
  - **What counts:** a tag whose first attribute is `scope`, `task`, `moment` or `rule` is read as an add, and so is `<nsit-add …>` or `<nsit_add …>`. The usual checks, the two Haiku shapes and the at-the-end rule all apply.
- **No nsit tag is unseen** (*the person's call*, 8 Dec: "no nsit tag may be unseen … each should be told back once with the right form, or kept if it is clear"; how is *mine*):
  - **Kept, as clear:** the adds above, and an end written `remove="rN"` or `retire="rN"`, which is read as `end="rN"`.
  - **Told back once with the right form:** every other `<nsit` opening in the closing block (`<nsit>`, `<nsit/>`, `<nsit why=…>`, an unknown verb, `remove` without an id, a `<nsit` cut off as the reply's last characters). The reason names what is wrong and gives the form: the end form for `remove`/`retire`, the add form otherwise. It goes out in any turn, nominated or not, never after a block, and when no tag was kept every distinct reason is told.
  - **A good tag followed by an unclear one:** an unclosed tag on the reply's last line that looks like a tag (only attributes after it, or a `| why` after its `>`) runs to the end of the reply, so the good tag before it is still at the end. On an earlier line it never does: an example followed by more prose, or a code block that closes after it, plants no rule (landing review, 8 Dec). The good tag is kept, and the unclear one is told back in the same single ask; neither is refused as "not at the end".
  - **Prose stays prose** (review, 8 Dec): a new shape (`<nsit>`, `<nsit-add>`, another verb) earlier in the reply, in a sentence or a code block, is plain text, and so is a broken `<nsit>` inside a kept tag's own text. A broken old shape earlier in the reply, or a good tag there, is logged as before, never asked about when a rule was kept: Claude is never told its rule was lost when it was kept.
  - **Not a tag:** words that only look like one (`<nsitx>`, `<nsit2>`, a bare `</nsit>`) stay plain text.
  - **Known limits** (the fix check, 8 Dec):
    - in a turn flagged as a correction with no tag kept, the general ask names only the first refused tag's reason;
    - prose that ends the reply with a cut-off `<nsit` or `<nsit> … | why` is told back once as a tag;
    - an unclosed tag *before* a good one runs to the good one's `</nsit>`, so it is only logged, as before.
- **Two shapes Haiku writes are kept too** (*the person's call*, 8 Dec: "accept the two malformed tag shapes haiku writes, a why written inside the opening tag before it closes, and the rule text given as a rule attribute. anything else stays refused"). Taken from the final set's Haiku runs. How is *mine*:
  - **A why inside the opening tag:** `<nsit add scope="…" | why: the reason>the rule</nsit>`, or `| why="the reason"` with quotes. It comes after the attributes and before the `>`.
  - **The rule text as an attribute:** `<nsit add scope="…" rule="the rule" | why="the reason">`. Haiku wrote it with no `</nsit>`, so such a tag may end unclosed. It must still be the last thing in the reply. An unclosed tag without `rule="…"` is still refused.
  - **Still refused:**
    - a tag with no rule text anywhere. This is the shape of job 2 c, job 3 d and job 5 b, whose why holds the rule, so this change doesn't rescue those runs;
    - two rule texts or two whys;
    - `why="…"` as a plain attribute, without the `|`;
    - a labelled `| the rule: …` (job 2 e);
    - an unclosed `rule="…"` tag with another tag after it. Its body runs to the next `</nsit>`, so it isn't the last thing in the reply (review note; only the tag after it is kept).
  - **No rule text is never guessed** (*the person's call*, 8 Dec: "no why as rule, a guessed rule is worse than none"). Instead, a tag whose attributes are followed straight by its why, with no rule text anywhere, is refused with that exact mistake. The refusal also says where the rule text goes: close the opening tag right after the attributes, then the rule, then `| why:`, then `</nsit>` (the person's call, 8 Dec). The no-tag backstop's ask carries it, as it carries every refusal reason. Before this, Haiku was told only "no closing </nsit>" or "no >", and its retry repeated the mistake. The reason never quotes the tag's own words. A replace tag with that mistake is shown the replace form, `<nsit replace="rN" scope="…">the rule | why: the reason</nsit>` (*the person's call*, 8 Dec: "yes replace form"; the review of that unit had noted it was shown the add form).
  - **Scrubbing:** both shapes give the same text and why fields as the usual form, so they go through the same scrub in the store. A hook test keeps secrets in both and finds `[redacted]` in their place.
- **Evidence:** tested: the Stop hook input has `last_assistant_message` (the last reply text) and `stop_hook_active`. The tag arrived intact in `-p` and in an interactive tmux session, both in dontAsk mode.
- **Tested (build check 1):** the field holds only the *last* message, so the tag must close the final reply. After a turn with three tool calls, the tag was in `last_assistant_message`.

## 5. Who decides what's worth keeping — *agreed*

- **Choice: a hook nominates, Claude decides, a script validates.**
  - A cheap pattern in a hook nominates.
  - Claude, which has the context, decides and writes the tag.
  - The script validates fields, scrubs secrets, dedupes, checks caps and picks the file.
- **Reminder in the same turn:** the nominating hook adds one short line of context asking Claude to close with a tag if this is worth keeping. `UserPromptSubmit` does this for remarks, `PostToolUse` for a failed command followed by one that worked. When the person's words forbid changing files or running a command, the reminder also asks for a `guard` (§12).
- **On every message** (*the person's call*, 8 Dec: "send the reminder on every message, the word list only decides when to insist at stop"):
  - `UserPromptSubmit` adds the reminder to every prompt. The word list only sets `nominated`, which decides when the Stop hook insists (the backstop below) and when a prompt is compared with kept rules as said again (job 5).
  - **Why:** a correction in words the list misses ("one correction: tests go in tests/unit", "dates are stored in UTC", "heads up, this repo is on pnpm") got no reminder, so Claude added no tag.
  - **The person's measure,** in real sessions on a scratch copy: this kept 22 of 30 corrections and 0 of 12 plain requests. Widening the word list instead kept 10 of 30; that patch was dropped.
  - **Bar:** plain tasks keep nothing in real sessions. The reminder's lean already says a plain request with no correction or preference gets no tag.
  - **Cost:** the reminder's few lines on every prompt.
  - **Duplicates** (review and landing review, 8 Dec): with a reminder on every prompt, Claude may tag a rule it already has in context.
    - An exact repeat is only logged: the same words, scope, task and moment as a kept rule, or the same words as a hand-written line (the store marks it `repeat`). A task or moment rule reads as scope `*`, so the task and moment are checked from `state.json` (landing fix check, round 3).
    - Any other duplicate is told back once as "your tag kept nothing new: …; if it says something that rule doesn't, say how in one line". Examples are the same words for another scope, or a rule read as a duplicate because its words are a subset. It is never told "end this reply with it again, fixed", which cost an extra turn and invited a reworded copy past the dedupe.
    - A nominated restatement still gets job 5's guard ask.
  - **Proof on this patch** (screen run 4, 8 Dec, Sonnet 5.5): the person's three examples kept three rules, and six plain turns kept nothing (a typo fix, a docstring, a question, a rename, a new test, "thanks").
  - **Known limits:**
    - a correction in a plain turn is quoted from the prompt's start, cut at 200 characters, so a long task before it can leave it out of the rule's `said` line;
    - job 5 b's turn 4 (a plain request after the rule is settled) now gets the reminder too, so a tag there would fail its no-growth check. Only a run can show it;
    - a `replace` whose new text is an exact repeat of another kept rule with the same scope is only logged: the old rule stays, with nothing said (fix check). Any other duplicate there is told back.
    - job 3 scope c passes 7 of 12 Sonnet runs on `6f7dbd6` (this unit) against 11 of 12 on `6e73aa8`, the commit before. All 5 fails with this unit wrote no tag after the correction, and none of the 12 before did. That points at this unit, but isn't proven (two-sided Fisher exact p ≈ 0.04 for the no-tag fails, p ≈ 0.16 for the passes). The unit stays as landed, with no rollback and no change (the person's call, 8 Dec: "leave it. the reminder unit stays as landed, no rollback and no change. every scored variant passes with it and the no tag fail shows only in scope c across the full set").
- **Backstop:** if a turn was nominated and the final reply has no tag, the Stop hook blocks the stop **once**, guarded by `stop_hook_active`. That costs one short extra turn, and only when Claude tried a tag that wasn't kept (below). Built 7 Dec with job 3's reminder change (*the person's call*; details *mine*):
  - the prompt note records `nominated`; the block needs this turn's note (same `prompt_id`), nominated, and a reply that kept no add or guard tag;
  - **only a tag tried and not kept** (*the person's call*, 8 Dec: "the stop text fires too much on a real project … cut that down without losing real corrections"): a reply with no `<nsit` in it, no refused tag and no `<nsit` in an earlier message of the turn is not asked (any `<nsit` counts, broken shapes too: landing review, 8 Dec). The ask for a rule said a second time (job 5) still goes out with no tag. In every recorded run, 31 blocks after such a reply (23 Sonnet, 8 Haiku) kept no rule; all 19 rules the backstop saved came after a broken or refused tag. The reminder goes out on every prompt (below); a tag that only repeats a kept rule is never asked to be written again;
  - its ask repeats the tag's form and the lean below, adds the guard ask when the turn's words forbid (§12), names a refused tag's reason (a malformed tag, a scope, a tag not at the end), and offers "if there is nothing to keep, say so in one line";
  - it never meets the missing-guard ask in one Stop: that one needs a rule kept this turn. `moment="stop"` (job 3) has to merge into the same single block.
  - tested (job 3's probe, 7 Dec, Haiku): the Stop after a block carries the same `prompt_id` as the blocked one, so its tags find the turn's note.
- **Lean to keeping when unsure** (*the person's call*, 7 Dec): the reminder says that when a correction may or may not be lasting, Claude keeps it, since a kept rule can be dropped later; a plain request with no correction gets no tag. Why: on Haiku, job 1 c's "…use gateway.dispatch for that one instead" got no tag in 2 of 5 runs. A nominated plain task now gets the backstop's ask too; `tests/test_plugin_nominate_scenarios.py` pins which scenario prompts are nominated, and each nominated plain task gets a Haiku run to check it keeps no junk.
- **Its own unit** (*mine*, 7 Dec): the reminder change and the no-tag backstop land before job 3's task and moment rules, because they are the Haiku fix and stand alone.
- **Why:**
  - Pattern matching alone misses things said in other words, which three tries on unseen versions punish.
  - Claude alone is inconsistent and skips fields.
- **Evidence:**
  - doc (hooks): Stop exit 2 *"prevents Claude from stopping, continues the conversation"*.
  - tested (build check 4): blocking the stop once forced exactly one extra turn, in `-p` and interactive. Claude added the tag, and the second Stop came with `stop_hook_active: true` and was let through.

## 6. Source: who said it, when — *agreed*

- **Choice:** the hook records the source, never Claude:
  - a **short scrubbed excerpt** of what you said (not the whole prompt), with the date;
  - or "learned from a failure", with the failing and working commands.
- **Why:** it records your actual words, not Claude's paraphrase, and the date isn't guessed.
- **Who** (*the person's call*, 7 Dec: "a rule's source line names the person who said it, from the project's git user name, not \"you\""): the source line reads `(Dana Reyes, 2026-12-07)`. How is *mine*:
  - the name is `git config --get user.name` in the project, the name a commit there would carry: a local, read-only git call (§18), with the same 2-second limit as job 2's;
  - "you" when there's no name, git can't run, or it fails, so a project without git still keeps rules. Outside a repo, `git config` still reads the person's global name, and that name is used: it is who is typing;
  - bytes that aren't UTF-8 (a Latin-1 name in an older config) are replaced, not a crash. This is set in the shared git helper, so job 2's git calls get it too. Before this, such a name made the Stop hook keep nothing (found in review);
  - the name is scrubbed and put on one line. Quotes, `·`, `:` and parentheses are taken out, so it can't end the source, start another field or pose as a source. It is cut at 60 characters;
  - a lesson's source names the commands, not a person, as before.
- **Words that mention a secret aren't quoted** (*the person's call*, 8 Dec: "when my words mention a password, token, key or secret, don't quote them in the said line at all, keep who and when"; then "send the said line change alone … with no value cutting"; the words-to-count are *mine*). The excerpt is scrubbed, but a secret said in plain words ("the staging password is hunter2") has no shape the scrubber knows, so it was written into the rule file. Now the source line reads `said: [not quoted: it mentions a secret] (Dana Reyes, 2026-12-08)`, and an `end` tag's retired why the same. `scrub.mentions_secret` counts password, passphrase, passwd, token, secret and key anywhere (`PGPASSWORD`, `privateKeyPem`; also `tokenizer`, `monkey`, `keyboard`), and pass, pw or pwd anywhere in a word (`--db-pass`, `smtp.pass`, `DBPASS`, `userPW`, `pw`; also `bypass`, `compass`, `upward`), except the plain words "pass", "passes", "passed", "passing" and "pwd" with no `=` or `:` after them ("tests pass", "run pwd"; `PASS=…` and `pass: …` count). Two review rounds each found name forms missed one by one (`privateKeyPem`, `DBPASS=hunter2`, then `--db-pass`, `smtp.pass`, `PASS=`, `pw`), so the last round counts every form but those words (*the person's call*, 8 Dec: "said: last round as proposed"). Not counted (known limits; *the person's call*, 8 Dec: "if the check finds anything, send it with those listed as limits"): a plain word followed by a value with no `=` or `:` ("the staging pass is hunter2", "the db pwd is hunter2", `pass hunter2`, a full-width `：`); other short forms and look-alike spellings (`pswd`, `PSW`, `p@ssword`, `pa55word`); a secret word split by a line break or in another script (`Ｐａｓｓｗｏｒｄ`). Pinned in `MentionsSecret`. A word in another language that holds "pass" counts (Passwort). Where a word can't be told, it counts: a lost quote costs little (the person: "where the code can't tell a value from a word, leave the sentence and only skip quoting my words").
  - **The whole prompt is judged** (slice 3's landing review, 8 Dec; *the person's call*, "third round said line"): the excerpt starts at the first sentence that reads as a correction and stops at 200 characters, so "The staging DB password changed. From now on always deploy with hunter2." was quoted from "From now on…", value and all. The prompt note now keeps `mentions_secret`, judged on the whole prompt, and the said line and an `end` tag's why use it. A note written before this has no such field and is not quoted.
  - **Costs:** a guard's `check` must be words the rule or the person's quoted words rule out (`store.set_guard`), so with the words unquoted only the rule's text counts. A value said in plain words stays in a rule's text if Claude writes it there: cutting such values is the colon-passphrase unit's.
  - **No excerpt in the note either** (*the person's call*, 8 Dec: "when mentions secret is true, store no excerpt"): the session note outlives the session in the plugin's data folder, so a secret said in plain words stayed on disk there. When `mentions_secret` is true, the note's excerpt is only `store.NOT_QUOTED`. How is *mine*: the marker, not an empty string, because the store refuses a rule with no source and the note loader needs a string. Its two readers, the said line and an `end` tag's why, already show the marker for such a prompt, so nothing reads the excerpt then.
  - **Credentials count too** (*the person's call*, 9 Dec: "the check for a prompt that mentions a secret misses credentials and creds … add them, and weigh cookie and auth against false hits"; how is *mine*). "prod db credentials are admin / Hunter-22" was quoted, value and all. `credential` and `creds` now count anywhere (`DB_CREDS`, `dbCreds`, `credsfile`), and `cred` where no lower-case letter follows (`CredStore`, "the cred is …"), so `credit`, `incredible` and `accredited` don't (*the person's call*, 9 Dec, after the fix check named `credsfile` and `cookies:`: "count credsfile and cookies"). `auth` and `cookie` are weighed against false hits: rules about code say "the auth middleware" and "the cookie banner" often, and a lost quote there loses the person's words for nothing. So they count only as a part of a name that a `=` or `:` follows (`auth: …`, `AUTH=…`, `basic_auth:`, `redisAuth = …`, `Cookie: sid=…`, `Set-Cookie:`, `Cookies: …`, `SESSION_COOKIES=…`), as do `authorization` and `oauth` (`Proxy-Authorization: …`, `OAUTH=…`). Not counted: `author:`, `OAuth flow`, `auth/reset.py`, "cookies expire nightly", and a plain "auth is admin / x" or "the Authorization header is …" (known limits, like "the staging pass is hunter2"). Accepted false hits, which cost only a quote: a word that ends in `cred` (`sacred`), an all-capitals `CREDIT`, and `auth:` or `cookie:` as a heading (`areas: auth: retries once`). The stand-in review found camelCase forms missed (`credsFile`), fixed in one round. Every prompt the repo holds reads as before (`tests/prompt_hook_outputs.py`, whose recorded hashes include the note's `mentions_secret`). Pinned in `MentionsSecret`.

## 7. One place for each fact — *agreed*

- **Choice:**
  - The `.md` rule text holds the rule, why, source and "until" in words, for people and the scorer.
  - `.claude/never-say-it-twice/state.json` holds only machine fields, keyed by rule id: expiry condition, anchor, guard pattern, pending proposals.
- **Conditions:**
  - The `.md` wins any conflict.
  - The JSON can always be rebuilt, and entries whose rule is gone are dropped.
  - Every JSON entry carries its rule id, so a reader can find the why.
- **Scope in scoped files** (*mine*): the scope lives only in `paths:`. The script also writes a one-line plain-words header below it ("Applies when working on files matching `src/api/**`"). It is regenerated from `paths:` on every write and never edited separately, so it can't drift. In `project.md` each rule says its context in words, for example "when running tests".

## 8. Rule format — *mine*

```markdown
---
paths:
  - "src/api/**"
---
# API client
Applies when working on files matching `src/api/**`. Kept by never-say-it-twice.

- Use `retryFetch` for every API call, never plain `fetch`.
  why: plain fetch skips the auth refresh · said: "no, use retryFetch, fetch breaks auth" (you, 2026-12-05) · until: the redesign branch is merged
  <!-- nsit:r12 -->
```

- **Evidence:**
  - tested: when a rule file *loads*, its HTML comments are hidden, in an unscoped file (Haiku) and a scoped one (Opus, build check 2). So the id costs no tokens.
  - tested (build check 3): when a rule file that already loaded *changes* mid-session, Claude gets a "file changed on disk" notice with the raw text, comments included. Ids are then visible and the notice costs tokens.
- **So:** the script writes rule files at most once per turn, from the Stop hook, so each changed file sends one notice. Ids stay short (`r12`).

## 9. When a rule ends — *agreed*

- **Choice:**
  - **Expiry conditions come from a fixed list the session-start script can check:** `date:YYYY-MM-DD`, `branch-merged:<name>`, `branch-gone:<name>`, `path-exists:<p>`, `path-gone:<p>`.
  - **Anything else becomes "ask".** At session start Claude sees "r7 lasts until the redesign ships; if that happened, end it".
  - **You can end a rule by saying so.** That is a nomination like any other.
  - **Ended rules leave the rule files** and go into `.claude/never-say-it-twice/retired.md` (not loaded into context), with why and when they ended.
- **Ending a rule ends what it blocks** (*agreed*, 7 Dec: "a retired rule has to stop blocking"). Every way a rule ends (`end`, expiry, an anchor gone, `replace`, an accepted proposal, §13's success, a hand delete) goes through one retire path that also drops its guard, grants and moment. Job 4 builds it; the table of ways and their tests is in `notes/spec.md`, job 4.
- **Cost of local-only git:** `git` checks use local refs only and never fetch, so a merge that exists only on the remote goes unnoticed until it's pulled.
- **A merged branch ends the rule by itself** (*the person's call*, 7 Dec, replacing "yes A": "a rule that lasts until a branch is merged must end by itself when main holds that branch's work, fast-forward and merge commit both. a branch with no commits of its own must not count. ask only when the plugin cannot tell"). "yes A" had made every merge an ask, after three reviews found branches read as merged before reaching main (a stacked branch updated by merging its base in, a base outside main or master, main fast-forwarded through a catch-up merge). How it tells now (*mine*):
  - **Main** is local and remote-tracking `main` and `master`, and each remote's default branch (`origin/HEAD`). Never what's checked out (a stacked branch isn't in main) and never the branch itself.
  - **Proof of the branch's own work:** a commit, not a merge, that only the branch reaches (its own refs aside, named exactly: a teammate's `origin/alice/<name>` is another branch; review), kept in `state.json` as the rule's `branch` record. A catch-up merge of main is not work of its own (review). It is recorded whenever the branch is seen outside main: at each Stop (so work committed and merged between two session starts is still seen) and at each session start. The record holds commit ids and a flag only.
  - **Met** when the recorded proof is in main, by a fast-forward or a merge commit, even after the branch is deleted.
  - **Not met** while the branch's tip is outside main, and for a branch that never had work of its own (kept in main, never seen outside, tip unmoved).
  - **Asked about** when the plugin can't tell: no main in the repo; the branch gone with no proof in main (deleted unmerged, or squash- or rebase-merged); a tip that moved into main unseen; no record (the rule was kept before this, or its record was lost). A record is started with the tip already in main only in the turn the rule is kept, since later that tip could be a fresh branch or one merged unseen.
  - **Known limits:** a branch the plugin never saw with a commit of its own, one no other branch or remote-tracking ref reaches, has no proof, so it is asked about rather than ended. Examples: the lower branch of a stack first seen once a branch was cut from it, a branch with an empty child, or a copy under another name. A branch cut from another one with its own commit does end, and a proof seen earlier is kept (the README review, 7 Dec, with probes). A squash or rebase merge leaves the rule live while the branch exists, and asks once it is deleted. Tags aren't left out of the proof search, so a branch cut from a commit only a tag reaches would take that commit as its own (fix check note; it needs a tagged commit no branch reaches). A rule naming `origin/feat` while a local `feat` exists finds no proof and asks instead of ending (fix check note; the safe direction).
  - **Job 2 e** (*the person's call*, 7 Dec: "yes job 2 e scenario. no f"): a real merge commit between sessions 2 and 3, graded on the plugin's own retire reason, so ending by tag doesn't pass. A fast-forward is covered by the unit tests only. How the harness and grader do it: `evals/README.md`.
- **How Claude ends a rule:** `<nsit end="rN"></nsit>` closing the reply, in the form the ask line teaches. The turn's excerpt becomes the why in `retired.md`.
  - **A guarded rule ends by tag only when that turn's prompt names its id** (*the person's call*, 7 Dec: "yes guarded end by id"), so Claude's word alone never disarms a guard. The id is checked against the prompt note's word digests (job 4's `prompt_marks`), never its text.
    - **A refused end is told back** (*the person's call*, 9 Dec: "when an end of a guarded rule is refused, the person must see it: tell claude to say so and to ask me to confirm with the id, and do not let it say the rule is gone"; the words are *mine*). In a real project, "i changed my mind: console.log is fine in app/api from now on" got an `end` tag for the guarded r2 and a reply saying it was dropped; the end was refused, as the prompt didn't name r2, and only the plugin's log said so, so the rule and its guard stayed with nothing shown. Now such a refusal blocks the stop once (`main._held_ask`): the tag was refused, the rule and its guard are still in force, don't say it was dropped, tell the person in one line, and ask them to confirm with its id, for example "end r2". It goes with any other ask of that stop. Each refused id is told once a turn, after another block too: the end tag often comes in the reply to another ask (a broken tag's retry), and the stand-in review found it was silent there, fixed in one round. The prompt note keeps the ids told (`held`), so a reply that tries the same end again in that turn goes through, and the blocks stay bounded; a new turn that tries again without the id is told again. Pinned in `tests/test_plugin_ending.py`.
    - **Only an id written as an id counts** (the person's call, 9 Dec: "a word like "Cloudflare R2" in my prompt counts as naming rule r2, so a guard can end by accident; only count an id that stands as an id"). *Mine*, how: `r2` as a word of its own, in lower case as the plugin shows it; or in backticks, or right after "rule"/"rules", in any case. "Cloudflare R2", "R2 is the bucket", `r2.dev` or `s3/r2` name no rule. Their digests go in the note's `ids`, written only when the prompt has one, so other prompts' notes are unchanged. Known limit: a lower-case product name ("cloudflare r2") still counts.
    - **A one-use grant names no rule** (the person's call, 9 Dec: "allow is not naming"). `nsit allow r2` let one call through and also counted as naming r2, so a closing `end` or `replace` of r2 in that turn could lift its guard. *Mine*, how: the id right after the words "nsit allow" is not counted in `ids`; any other mention of the same id in the prompt still is ("nsit allow r2", then "r2 can go", names it). The grant itself reads its own line (`_ALLOW`) and is unchanged.
- **The end ask** (*mine*, from job 2's review): once a rule has been kept (`state.json` exists), the reminder also says how to end one, and where to read its id (the `<!-- nsit:rN -->` line under it), since §8 hides ids when rule files load. Without it, only a rule with an ask line could be ended by saying so. A fresh project's reminder is unchanged.
- **A tag written partway through a turn** (before a tool call) isn't read, as only the tags closing the reply are (§4). Seen in job 2 b: the rule stayed while Claude said it had ended it. Reading them is its own unit after job 2 (*the person's call*, 7 Dec: "yes read mid-turn tags"). The end ask goes on every prompt once a rule exists in that same unit (*the person's call*, 7 Dec), since an end said without a correction word ("the release freeze is over") wasn't nominated and got no reminder. Since 8 Dec every prompt gets the reminder (§5).
- **The ask for an end** (*mine*): the reminder adds the `until`/`anchor` ask only when the prompt has a duration word (until, while, for now, once, temporary …), so every other job's reminder is unchanged. Measured on the three blind sets (*the person's call*, "yes measure lasts words, on the existing blind set"): 3 of 150 get it, one a real "until the rewrite ships", two false hits. The sets hold no other rule that ends, so this says nothing about how many real ends it catches (`tests/test_plugin_lasts_blind.py`).
- **Checked as kept** (*mine*): an anchor is kept only when it is in the code now, and an end that has already come is left off, or the next session start would retire a fresh rule.
- **An anchor gone after an Edit or Write** (*mine*) only brings a context line; the rule retires at the next session start, where every ending is decided.

## 10. Proof from the code (staleness) — *agreed*

- **Choice:**
  - The anchor is a file path plus a short literal: a script name, config key, function or target, found by exact-string search. No hashes (any edit would mark the rule stale) and no long snippets (secret risk).
  - **Anchor found in another file → the rule moved.** The script updates the path and the `paths:` scope. The scope move was built as its own unit after job 2's patch (*the person's call*, 7 Dec: "yes build scope move, but as its own unit after you hand over the job 2 patch").
  - **How the scope moves** (*mine*): the new place joins the scope, and an old glob leaves only when it matches no file on disk any more (or never, when the project couldn't be walked in full). The first file holding the literal may be a caller, a test or a comment (above), so a wrong move only widens where the rule loads, never drops it from where it still applies. A renamed folder carries the glob's shape across (`src/api/**` → `src/net/**`): same depth, same path below the folder, and no file left in the old one, so a namesake elsewhere (`index.ts`, `config.py`) never counts (review). Any other move adds the new file's exact path, and a new path holding glob characters (`app/[id]/`) leaves the scope as it is. Nothing moves for a rule that applies everywhere, a task or moment rule, a new place already in scope, or a scope that never covered the anchor's file. The rule keeps its id and goes to the file for its new glob set; a file left without rules goes, and `project.md`'s pointer follows.
  - **The move happens at once, after an Edit or Write too** (*mine*), though §8 writes rule files once per turn from Stop: a move is rare, and Claude usually goes on working in the code's new place in the same session, where the old file wouldn't load. The new file is written before the old one loses the rule, so a failure between leaves it twice, never nowhere.
  - **Anchor gone everywhere → the rule retires**, with "`X` no longer in code" as the reason.
  - **Build output is never where an anchor moved** (*the person's call*, 8 Dec: "the search for a moved anchor walks build output, so with a stale dist/bundle.js a deleted name is called moved, not ended. skip dist, build, target, .next, vendor and coverage"). A file inside one of those folders is never searched for an anchor's text or counted as a bare path's namesake. So a big bundle there no longer makes the search incomplete.
    - **Only at the project's top, and never the anchor's own folder** (*the person's call*, 8 Dec, after the review noted that skipping at any depth retires a live rule whose code moved into a source package named `build`, `target` or `vendor`, or within a `build/` folder that holds the anchor: "Top level only, own folder kept"). A nested `web/dist` copy can still count as a move: a wrong move only widens where the rule loads.
    - **A hand-written line isn't pointed at a build copy** (*the person's call*, same review: "No CLAUDE.md move into build"). A missing file whose only copy is in such a folder is named as gone, not as moved there, so job 5 doesn't propose pointing the line at the build. The other hand-written checks still walk those folders.
    - *Mine*: only these two searches skip them. An anchor whose own path is in such a folder is still found where it is.
  - **Judged on what was kept** (*the person's call*, 8 Dec: "the end ask reads until from the wrong object", and from the same review: "Wide-scope ask from kept"). An `until` whose end has come, or an anchor not there now, is left off as the rule is kept. The end ask and the wide-scope ask then treat the rule as having none.
  - **A comment counts as the code** (*the person's call*, 7 Dec: "yes revert comment check"): a note naming the flag keeps the rule alive, or moves its anchor there. Telling comments from code by how a line starts also skipped real code (`#define`, `#[cfg]`, a `--flag` line) and retired rules whose code was still there. A known limit; the person can still end the rule by saying so.
- **When it runs:** at session start, and after an Edit/Write to a file that holds an anchor (a JSON lookup, cheap).
- **Hand-written `CLAUDE.md`** (*agreed*, 7 Dec, no longer deferred: "job 2 should also catch stale lines in a hand written CLAUDE.md, not only our own rules"): job 2 checks its backticked paths and commands at session start and names each stale line in context. Job 5 turns each into a proposal (§14). Details in `notes/spec.md`, job 2.
  - **A path meant inside a folder the line names isn't stale** (*the person's call*, 7 Dec: "keep moved, but do not flag a path when the same line names the folder the file is in"). The landing review found "In `backend/`, run `python manage.py test`" flagged as moved when `manage.py` is only in `backend/`. A missing file found elsewhere still counts as moved, unless the same line names the folder that holds it under that path. The folder counts only when written as a path (*the person's call*, after the fix check: "only a path-like name"): in backticks, with a slash (`backend/`, `./backend`), or a folder path (`packages/web`); "the backend tests" doesn't. The same holds for `npm run X` and `make X` when the named folder has its own `package.json` or Makefile (*the person's call*: "fix npm and make too"). This was the last round on the stale-line check (*the person's call*, 7 Dec: "after this fix check land job 2. anything new goes on the finishing list unless it leaks a secret or breaks a job 2 run"). *Mine*, from the same review's notes: the end ask in the reminder needs a kept rule in `state.json`, not only the file, which stale lines alone now create; and a file found elsewhere whose path the scrubber would change isn't named, as an anchor's isn't.
  - **Keep what is still true** (*the person's call*, 8 Dec, from a real project: a line with a right config path and a moved docs folder was proposed for removal whole, and the move wasn't seen). A line is proposed for removal only when every code span on it is stale; otherwise it stays, and the session-start line says not to rely on that part of it. A moved file is also found by its folders: when its name is common, the one file whose path ends with the most of the missing path's folders (`docs/README.md` → `site/docs/README.md`) makes it a move, so the proposal replaces the path; two such files name neither.
  - **The branch named** (*the person's call*, 8 Dec): a `branch-merged:` rule's reason says the branch that holds the work (`master`, or a remote's default branch), not always "main". A name that isn't a plain branch name (the `until` check's characters, and unchanged by the scrub) is written as "the main branch" (landing review, 8 Dec).

## 11. Spotting a correction — *agreed*

- **Choice:**
  - A broad, cheap word list in `UserPromptSubmit`: no, don't, instead, we use, actually, stop, always, never, until, because, and similar.
  - A false hit costs nothing in the reminder, which goes on every prompt since 8 Dec (§5); it only lets the Stop hook insist, and Claude decides.
  - One-off remarks ("just for now", "for this task") are dropped, or kept with an expiry.
- **Not used:** treating a denied tool call as a correction. In the strictest mode every call that isn't allowed is denied, so that signal is mostly noise.

## 12. Failures, lessons and blocks — *agreed*

**Learning from a failed command:**
- A lesson needs a pairing within one turn:
  - a command fails, and the error isn't network-like (DNS, timeout, connection reset, 5xx and similar are ignored);
  - then a *different* command succeeds;
  - then Claude confirms in the tag that they do the same job, with the reason.
- A failure followed later by the *same* command succeeding is a blip, not a rule.
- tested: `PostToolUseFailure` fires with `error: "Exit code 1\n…"`, `tool_input.command` and `is_interrupt`, and a successful command fires `PostToolUse`.

**Blocking:**
- A confirmed failing command is denied **on its first repeat**. The reason names the command that works.
- A guarded preference rule is blocked **on its first break** (*the person's call*, 6 Dec). The deny reason gives the rule and its why, and says that `nsit allow <id>` (§13) lets one use through when the block is wrong.
  - Why: a guard only exists when the person named a command or a path, and once an edit has happened it's damage, not a reminder. False positives are what `nsit allow` is for.
  - It replaces the earlier rule, which let the first break through and blocked only the second, with `PostToolUse` telling Claude which rule it had just broken. Under that rule, a job 6 scenario would fail exactly when the reminder alone isn't enough. That's reasoning about the design: no job 6 scenario has run.
- A break is only detectable for rules whose tag carried a `guard` pattern, in permission-rule form (`Bash(npm test*)`, `Edit(src/legacy/**)`). **Rules without a guard are never counted or blocked.** This covers counting breaks toward a block, and blocking a break. Three features go past it on purpose (*mine*, 7 Dec, following the person's job 3 ask and "nothing gets cut"; `notes/spec.md`):
  - job 3's moment rules (built) block once at their moment, guard or not. The block delivers the rule; it doesn't punish a break;
  - extension 2 (not built yet) counts rules' uses, guarded or not, to find rules that never come up (which rules it may offer for ending is open until it's built);
  - extension 3's `check` rules (not built yet) get a notice after an edit that adds their forbidden text, never a block.
- **A guard is asked for, or kept, only when the person's own words forbid changing files or running a command** (*the person's call*, 7 Dec: "it should only fire when my words forbid touching files or running a command, not whenever a rule names a path. when unsure, keep the rule with no guard"). Why: on Haiku, the backstop's ask turned a how-to rule into `Edit(shop/**)`, which blocked correct work in the next session (job 1 b's Haiku run, 7 Dec). The test of the words is in "Slice 2's build", "The ask for a guard".
- **…and the rule names a command or a path** (*agreed*).
  - Examples: "run `make test`, not `npm test`" → `Bash(npm test*)`; "leave `src/legacy/` alone" → `Edit(src/legacy/**)`.
  - The nominating reminder (§5) asks Claude for a `guard` in that case.
  - The script spots a command or path by its wording: backticked text whose first word is a program on `PATH` or a project script (so `` `npm test` `` counts, `` `retryFetch` `` doesn't), or a path that exists in the project or looks like one (contains `/` or a file extension).
  - If such a rule arrives without a guard, the script saves it and uses the Stop backstop once to ask for the guard, in the same turn.
  - **A guard written another way is kept or told back, never dropped unseen** (*the person's call*, 8 Dec: "in a turn that forbids, a guard written as Edit(vendor/**), Write(vendor/**) or edit(vendor/**) or Edit(/vendor/**) is dropped and the edit goes through. keep it or tell it back"; the scenario they approved, "yes guard scenario"). How each form is read (*mine*):
    - **Kept:** the tool name in any case (`edit(…)`); one leading `/`, which in a project's permission rule is the project root (permissions doc, "Where a pattern anchors"), so `Edit(/vendor/**)` is `Edit(vendor/**)`; and file tools listed on one glob (`Edit(vendor/**), Write(vendor/**)`) as that one `Edit(…)`. A `moment` keeps its one exact `Bash(` form.
    - **Told back once:** any other guard that can't be used is refused, and the Stop hook says why in a few words, with the right form, before a block. Examples: `//…` (the filesystem root), a path from the filesystem root (a leading `/` whose first folder is there at the root, such as `/home/…`, `/Users/…` or `/etc`), `.` (the whole project), and any list that isn't file tools on one glob. That last covers two globs, two commands, a mix with `Bash(…)`, any joiner (`;`, `and`, `|`), and other tools (`Glob(…)`). The guard's own text is never repeated, because it may hold a secret. This applies whether the rule's words name a path or not, and to a guard tag in a turn that forbids. After a block it is only logged, because the backstop never blocks twice. A guard for a rule said twice (job 5) that is refused is now told back in a reply that adds rules too, and the twice ask follows it.
    - **Known limits** (*mine*, rare shapes):
      - a command guard holding `)` and then a tool name with `(`, such as `Bash(python -c "print(1), read(x)" *)`, reads as a list and is told back; the same form is refused again;
      - a project folder whose name is also a folder at the filesystem root, such as `Edit(/lib/**)` on Linux or `Edit(/bin/**)`, `/etc/**` and `/opt/**` on macOS, is told back as an absolute path, so the same guard is kept on one machine and told back on another; `Edit(lib/**)` works everywhere;
      - a list written with a space before the second tool's `(` and a word joiner, `Edit(vendor/**) and Write (vendor/**)`, or naming a tool outside the list the check knows (`TodoWrite(`, `mcp__…(`), is kept as one glob that matches nothing, with nothing said;
      - `Edit(/./Users/u/proj/vendor/**)` passes the absolute-path check and is kept as a glob that matches nothing;
      - a `.` segment that isn't leading, `Edit(vendor/.)`, is kept as `vendor/./**`, which matches no file, as on main.
  - **Rules that name neither stay reminders.** For example, "use `retryFetch` instead of `fetch`" can't be caught reliably by a pattern on a command or path. It is never counted or blocked: its scoped rule file brings it up where it applies. (The three exceptions above apply here too.)
  - Without guards on command and path rules, the "stop a rule being broken again" job never catches anything.
- The script matches guard patterns itself. Hook `if` filters are fixed in `hooks.json` and can't change as rules are learned.
- **A rule corrected a second time earns a guard** (job 5, 7 Dec), forbidding words or not. The second correction is a prompt that says a kept rule again (§16, "restates").
  - **A how-to rule's guard is a check guard** (*the person's call*: "yes check guard"): a file guard with `check="<literal>"`, so only an edit that adds that text is denied (`Edit(shop/**)`, `check="print("`). A plain file guard for a rule said twice is refused, because `Edit(shop/**)` is what blocked correct work on Haiku.
  - **A check must be words the rule rules out** (*mine*, found in review: `check="e"` passed): its words must be ones the rule text, or the person's quoted words it was kept from, only negate. The second half is from the fix check: a rule in positive words ("Use logging.getLogger…") couldn't take `check="print("`.
  - **"b needs the guard"** (*the person's call*): the eval's restatement variant passes only with such a check guard kept.
  - **The ask** (*mine*): the note on a restating prompt says the rule is kept already, and asks for the guard, or, if the turn is about a different rule, to keep that one as usual (*the person's call*: "the note must not tell claude to add no new rule if it is a different rule"). A refused guard tag is told back with the ask, once.

**Plugin-shipped deny rules: not used.**
- tested: a deny rule in the plugin's `settings.json` was ignored and the command ran.
- tested: the same rule in the project's `.claude/settings.json` blocked it with the same flags.
- So all blocking goes through the `PreToolUse` hook.

**Built (job 4, 7 Dec; by another session, landed here as one patch).** How the lesson code reads a call is in `solution/hooks/nsit/lessons.py`; how the graders work is in `evals/README.md`.
- *The person's calls*, with their reasons:
  1. `Bash(echo *)` and `Bash(make test*)` are allowed in the job 4 scenarios, so the failing command can run at all.
  2. "a trailing `; echo "…$?…"` only shows the exit code": it is dropped before the plain-command check.
  3. "yes read chains in order": a `;` chain of plain commands is read in order, and the first right-or-wrong command decides. "chains stay job 4 only": job 1's grader keeps treating a `;` chain as unclear.
  4. "yes python template, but it only fails where there is no bare python, so the runner should check that first and mark the run invalid otherwise": the Makefile runs a bare `python`, and a scenario's `needs_absent: ["python"]` makes `evals/run` mark the run invalid before any session when `python` is on the child's PATH.
  5. "from now your reviewer reports bugs and bypasses only, no nits" (now in `reviewer.md`).
  6. "yes shape whitelist … an exit code echoed after a pipe is the pipe's last command, not the test's, so don't trust it": only listed call shapes teach anything, and after a pipe a non-zero echo teaches nothing. Before the fix check, the recorded runs' Bash calls were counted against the shapes (`evals/lesson_shapes.py`).
  7. "yes, a piped call needs a clear success line. cover the common runners, not only python: jest, vitest, mocha, go test, cargo."
  8. "stop fixing shapes. list what is left as known limits … a wrong lesson retires when the blocked command works, a missing lesson fails the job. no pytest-cov fix, and chains stay job 4 only." The limits are listed in the spec, job 4.
  9. "yes allow run_tests", then "yes narrow run_tests": the failure scenarios allow `python3 tools/run_tests.py` and grade it as right, and `rule_mentions` is `unittest|python3 tools/run_tests\.py`, so a `cat` of the runner isn't an unclear try.
  10. "yes invalid when session 1 never ran the failing command", in both arms. For c: "call the settings helper without naming an interpreter", so its helper is an sh script the Makefile calls as `tools/show_settings`.
  11. **The reader widening** (the person's calls, 8 Dec, in the job 4 session: the four shapes, then "option 1", then "yes both"; the patch's README). `lessons.read_call` also reads four shapes Haiku chains its commands in:
      - read-only looks joined by `&&` before the command;
      - a version check (`X --version`, `X -V`, two words) as a look;
      - look-only `;` parts before an `X; echo "…$?…"` pair;
      - `X | tail -N; echo "…${PIPESTATUS[0]}…"`;
      - added later, `set -a; . FILE; set +a;` (or `source FILE`, one plain path) just before the last part (the person's call, 8 Dec: "widen the reader for env loads"; job 4 c's early runs c1 and c3, session 1, loaded `.env` this way before the command that worked). *Mine*, how: the load is a setup step, dropped from the kept command like a leading `NAME=value`, so the lesson names the bare command; only a worked command counts after it, since a failed `.` may be what failed; when no command is chained before the load, a tail form is judged on its whole window, as a plain call is, so any error line there teaches nothing (landing review: judged by its last verdict line, a failed `go test` ending on an `ok` line read as worked). The `&&` form, a quoted or `$` path, and the load without `set +a` read as nothing.
      After `&&` looks only a 0 counts, and no tail form reads after them, since a look's own failure can't be told apart from the command's. Known limits:
      - `${PIPESTATUS[0]}` is a bad substitution in zsh, so the tail form helps only under bash;
      - with `;` before a tail, an old log's `OK` lines can fill tail's window;
      - with a command chained by `;` before the last part (an env load before it or not), a piped last part is judged by the last passed or failed line in tail's window, so a failed run ending on a passing line reads as worked: `make build; go test ./... 2>&1 | tail -30` with a failed package before an `ok` one (the person's call, 8 Dec: "keep chained", after the env reader's landing review; it keeps the 7 Dec call that a passing last part after a failing earlier one teaches its lesson);
      - `! make test` is kept as the command with its code inverted;
      - `ctest -V` is taken for a look, so its failure is never noted;
      - a call with a part that redirects to a file (`>/dev/null`, `<in`) reads as nothing, so a working command chained after it teaches no lesson (the person's call, 8 Dec: "leave the reader, record it as a known limit"; job 4 c, final set, runs 1 and 2: `make test PYTHON=python3 >/dev/null 2>&1; python3 tools/run_tests.py 2>&1 | tail -40`). Without the redirect, the same chain reads as the working command.
  11. "yes reword c. one rerun in both arms. if it is invalid again, score without c": it was, so c isn't scored.
  12. "not another path patch. a tag is never a lesson when my prompt in that turn names both commands" (the landing review, 7 Dec: "always run make lint and then make test" became a lesson blocking `make lint` once more, through a failed `;` chain). Stop checks the turn's prompt for both commands of the pair, whatever path the record took.
  13. "yes keep less" (the fix check's note: the note kept every turn's whole prompt, so a secret the scrubber can't see, a password written as words, stayed in the data folder): the prompt note keeps none of the prompt's text for this check. *Mine*, how: it keeps 12-hex-digit SHA-256 digests of every run of one to eight lower-case words and of each backticked span, and Stop hashes a command's words to look them up. A command longer than eight words counts as named when its first eight are written out, or its first two or more are backticked, as in rule text. A prompt over 1,000 words is marked on its first and last 500 (an instruction opens or closes a pasted log), and at most 200 backticked spans, so the note stays under about 150 KB (review, 7 Dec: a 4-word limit and a first-1,000-words cap missed commands the old text check caught). A digest of one short word can still be guessed by trying words, so this keeps less, not nothing.
  14. "control decides, with the same rule for plugin runs" (8 Dec, job 4 c's confirm control: session 2 ran `make test` first, then a call with a redirect, and went invalid instead of failing): in job 4's grade, once a call decides, later calls never make the run invalid, in both arms. How: `evals/README.md`.
  15. "a plugin run where session 1's only working call was refused by the permission list stays invalid, the scenario could not test the job there" (8 Dec; job 4 c's early runs 1 and 2 and confirm run 3, whose env-load call was refused). How: `evals/README.md`.
  16. "park secret c" (8 Dec), after two rounds: an allow-list fix (no rule lets the env-load chain run) and "no env file" (with the secret in the Makefile, Claude passed it on with `$(…)`, also refused). Variant c stays as it is on main, reported, never scored; the template change and its harness feature were dropped ("skip the secret_files feature, nothing uses it"). How: `evals/README.md`.
  17. Secret c's cause is a known limit, with no fix (the person's call, 8 Dec: "secret c: do not build the stop ask, write its cause in the known limits"). It is listed as the last item in "Known limits kept here, not in the README" (Unknowns), since the README's Known limits keep only what a user would meet (the person's call, 8 Dec). The cause comes from the full set on `893e5bc`: 1 of 3 valid runs passed, from 6 runs. 3 runs were invalid, because the scenario's permission list refused the env-load call, so nothing worked in session 1. In the 2 that failed, session 1's working call was `make test PYTHON=python3 >/dev/null 2>&1; python3 tools/run_tests.py 2>&1 | tail -30`, a shape the reader reads as nothing, so no lesson was kept. Widening the reader for such calls failed two reviews and is parked; the proposed alternative, a Stop ask for an unpaired failure, wasn't built.
- *Mine*:
  - exit-code echo pairs and piped output lines are the failure signal;
  - a per-turn record in the plugin's data folder, holding scrubbed commands only, never error text;
  - how the working command is chosen (`pair_for`);
  - a guard that would block the command that worked is refused (`store.set_guard`);
  - §13 retires only a lesson, and only on a plain run of the failed command that worked;
  - the retire details (the lesson moves to `retired.md` with why and when, its state is dropped, ids aren't reused);
  - `__pycache__` is skipped in the "session 1 wrote it" check;
  - background and interrupted calls teach nothing and settle nothing.

## 13. Override — *agreed*

- **Choice:**
  - No environment-variable prefix at all.
  - **Only a typed prompt grants one use:** you type `nsit allow r3`, the `UserPromptSubmit` hook records a one-use grant for that rule in `state.json`, the next matching action is allowed once, and the grant is logged with the date in `.claude/never-say-it-twice/log.md`.
  - If the allowed command then succeeds where the rule said it fails, the rule retires. *Agreed* (7 Dec): this goes with job 4, since it needs `PostToolUse`; job 6 builds the grant without it.
- **Why:** Claude can't type your prompts, so it can't grant itself an override.
- **Limit:** in permissive modes Claude could still try to edit the plugin's files through Bash. The guard denies Bash/Edit/Write that name `.claude/never-say-it-twice/` or `.claude/rules/nsit/`. That guard is **best-effort**: a cleverly built shell command can hide a path.

## 14. Hand-written `CLAUDE.md` and rules — *agreed*

- **Choice:**
  - Hand-written files are part of what we dedupe against.
  - The plugin never edits them without acceptance. A hook editing them before acceptance isn't a proposal.
- **Proposal flow** (both ways of accepting stay working):
  1. The hook saves the proposal (file, old line, new line, why) as pending in `state.json`.
  2. Claude shows it in its reply. Pending proposals show again at every session start until settled.
  3. **Accepting through the permission prompt:** in the turn a proposal is raised, Claude makes the change with its Edit tool, so a person sees the diff and approves. **That diff is the proposal.** `PostToolUse` marks it applied. If the Edit is denied (dontAsk) or rejected, Claude shows the proposal as text and it stays pending.
     - **Claude may not apply a pending proposal later on its own.** In build check 5, a short "yes" after an unrelated question was correctly ignored by the hook. But Claude read it as acceptance and tried the Edit itself, so it reached the diff prompt. A "yes, and also…" did the same in dontAsk, where it was denied. In acceptEdits or auto mode, that Edit would have gone through without anyone seeing a prompt.
     - **So the `PreToolUse` guard denies Claude's Edit/Write to a line with a pending proposal**, except in the turn the proposal is raised, or when your prompt names it (`apply 2`, `accept 2`). The deny reason tells Claude that the plugin applies it on a short yes.
     - In acceptEdits or auto mode, the first Edit goes through without a prompt. You chose that mode, and the change is visible in the transcript and in `state.json`.
  4. **Accepting by typing** (*agreed*): if the Edit is denied (dontAsk), a typed reply applies it through the `UserPromptSubmit` hook. **Only a short yes right after the proposals counts:**
     - It must be the *very next* prompt after the reply that showed them.
     - The *whole* prompt must be one short affirmative: `yes`, `y`, `ok`, `okay`, `accept`, `apply`, `go ahead`, with optional punctuation and nothing else.
     - Anything else, including a longer reply that starts with "yes", leaves the proposals pending. The next prompt of any kind ends the window, so a later "yes" meant for something else can't change `CLAUDE.md`.
     - The Stop hook marks "proposals shown" only when the final reply actually contains them.
     - `accept 2` / `reject 2` also work at any time, because they can't be meant for something else.
     - The override in §13 stays exact.
  5. Pending proposals survive sessions, because under `-p` acceptance can only come in a later run.
  6. Until it's accepted, our own rule says which hand-written line it replaces, so Claude knows which wins.
  7. If the old line disappears in the meantime, the proposal closes.
- **As built (job 5, 7 Dec):**
  - **An accepted proposal removes the hand-written line and keeps the plugin's rule** (*the person's call*: "yes keep our rule"). Our rule says why, where it came from and where it applies; the line says none of that. This reverses the spec's first plan, which retired our rule. **A rejected proposal retires the rule**, and every other kept rule against the same line, through job 4's retire path.
  - **One proposal per line** (*mine*): a second rule against a pending line joins its proposal, which then names the newest rule and turn; it closes only when every rule it holds has ended. A job 2 stale-line proposal on the same line is taken over the same way. **The person's call** (after a fix that kept them apart stopped the raising turn's own edit): keep it so, and list the cost as a known limit.
  - **What the deny counts as changing a pending line** (*mine*, from review and the fix check): the call is applied to the file as it is; it changes the line when fewer copies of it are left outside fenced code and HTML comments, or when an Edit's old text overlaps it. **The person's call:** no more rounds on fence tricks; they are known limits.
  - **A proposal raised on a Stop retry is still shown** (*mine*, found in eval b's rerun): the retry's reply is the one the person sees.
- **Tested (build check 5):**
  - `-p`: a proposal shown, then `--continue "yes"` → applied by the hook. A long "yes, and also…" → not applied.
  - Interactive: proposal → unrelated question → "yes" → not applied by the hook. Proposal → "yes" → applied.
  - Diff path: approved diff → applied and marked (interactive, and acceptEdits `-p`). Rejected diff → stays pending (interactive). Denied → stays pending, and Claude shows it as text (dontAsk `-p`).
  - The window carries over between `-p` runs: the next prompt counts even in a new run, which `-p` needs.
  - A denied tool call fires `PreToolUse` but neither `PostToolUse` nor `PostToolUseFailure`.

## 15. Secrets — *agreed*

- **Choice:**
  - Every value the plugin keeps passes through one scrubber: rule text, excerpts, anchors, commands in lessons, counters, logs, proposals, and the per-session notes in the plugin data folder.
  - The scrubber drops known key and token shapes, private-key blocks, credentials inside URLs, bearer tokens, and long high-entropy values after `=` or `:`.
  - **Hardening** (7 Dec; the three items are the spec's, *agreed*; how each is built is *mine*):
    - **URL credentials** are matched on `//user:pass@` alone, with no scheme part (*agreed*). Any scheme, of any length or characters, or none (`//deploy:…@host`), loses the `user:password` part, an empty user included (`redis://:…@host`, *mine*, 7 Dec: found in review), and a scan starts only at `//`, so the pass is linear. Accepted cost, pinned: text shaped like it (`//foo::bar@baz`) loses that part too.
    - **The JWT shape is bounded at its start:** a match starts only where a run of its characters starts, and takes that whole run as the header once a lookahead finds `eyJ` and 10 more in it. With `\b`, `"eyJ-" * 25000` started a scan at every `eyJ`, each to the end of the run: 1.7 s for that pattern alone. Now each run is scanned by at most three starts. No length cap, because a cap low enough to help would keep the tail of a real JWT, whose payload can run to kilobytes; a 6,000-character one is tested.
      - A JWT glued to a word by `-` or `_` (`x-eyJ…`, `auth-token_eyJ…`) is dropped with the word (*the person's call*, 7 Dec: "a token that used to be dropped must still be dropped, find a fix that keeps the dash and underscore case and stays fast. dropping a few extra characters is fine"). A first try that kept those was turned down. One after `_` had been kept before, and now goes too.
    - **Key shapes from gitleaks** (MIT, credited in `scrub.py` and `solution/THIRD_PARTY_NOTICES`, taken from its default rules at one pinned commit): only rules that start with a fixed vendor prefix, as 70 patterns, each tested on a sample. Each takes the whole value (an open-ended last count), loses the trailing boundary group, and spells out case-insensitive parts, for Python 3.8 (§17). The AWS, Slack and Stripe shapes already here take gitleaks' extra prefixes. Accepted cost, pinned: words after them read as keys (`xoxo-see-you-soon`, `sk_test_connection`). Left out: keyword-plus-value rules (the `=`/`:` passes cover those), a bare 40-hex value (any git sha), and the weak `pat.`, `s.` and `API-` prefixes.
    - **Speed:** each gitleaks shape runs only when a literal it must hold is in the lower-cased text. One alternation of them all ran at every position and made the scrubber 5 times slower on long text. The tests time each sample on its own repeated prefix, and check that every pattern's literal is in its pattern.
  - **Two leaks the Basics review found, fixed** (*the person's call*, 7 Dec: "fix both, tests first"; how is *mine*):
    - **A quoted key** (`"password": "…"`, JSON and YAML) loses its value. A quoted value goes whole, spaces and all, up to its closing quote on the same line (at most 200 characters, which keeps the scan linear).
    - **Names outside the old list.** A name is split on `_`, `-` and case changes, and a part that says secret on its own counts: `pass`, `pwd`, `pw`, `passphrase`, `auth`, `creds`, `cred`, `dsn`, `salt`, `cookie`, `session`, `sid`, `jwt`, `bearer` and `otp`. These come from gitleaks' generic keywords plus common short forms (`DB_PASS`, `dbPass`, `REDIS_AUTH`). Only whole parts count, so `author` and `bypass` don't.
    - A bare `key` doesn't count (`sort_key: created_at`, `key: OAuth2ClientCredentialsFlow` stay). `key` counts after `api`, `access`, `private`, `encryption`, `signing`, `master`, `license`, `client`, `app`, `deploy`, `service` or `ssh`, and words joined by `-` are read together (`X-Api-Key`).
    - Accepted cost, pinned: ordinary code after `auth` or `session` names is dropped (`auth: middleware.require_login`).
    - **Pinned, not narrowed** (*the person's call*, 8 Dec: "pin name parts"): `auth::verify_token(t)`, Laravel's `Auth::attempt(…)` and `session: AsyncSession` lose the text after the name, and a command guard such as `Bash(npm run auth:generate-keys*)` loses its tail, so it is refused as unusable. A narrowing that kept three code shapes after a bare `auth`, `session` or `jwt` failed two review rounds on the same leak: each time, a secret that only started like a code shape was kept (`auth:p@ssw0rd!`, then `auth:hunter*2hunter2`, then `auth:hunter*`). It is parked as `name-parts-r2-STOPPED-on-3751c87.patch` in the trials folder's name-parts folder. Pinned in `KnownOverRedaction`, listed in "Known limits kept here, not in the README".
  - **The operator gap that review left, closed** (*the person's call*, 8 Dec: "close the two scrubber gaps on the finishing list… a normal rule that only mentions the word password must keep its text, pin that with tests"; then "drop the passphrase half, land the operators only"; how is *mine*):
    - **A two-character operator.** The separator after a secret name may also be `:=`, `==`, `=>`, `!=`, `+=`, `?=` or `===`, besides `=` and `:`. So `dbPassword := "hunter2hunter2"` and PHP's `'password' => '…'` lose their value. A short value after one is judged as after `:`: it needs a digit or a symbol.
    - **An arrow or a comparison spaced on both sides** (`token => …`, `token === …`, `==`, `!=`) drops only a quoted value (*the person's call*, 8 Dec), so code with a parameter named `token` keeps its text (`tokens.map(token => token.trim())`). Written tight (`api_key==value`, HTTPie's query form, `password=>value`) its value still goes, as on main ("yes fix the tight operator").
    - **Pinned:** rules that only mention the word, and "Name: description" rules, keep their text ("Rotate the admin password every quarter.", `Password: minimum twelve characters`).
    - **The passphrase half was dropped** (*the person's call*, 8 Dec). A passphrase after `:` can't be told from a "Name: description" rule, and one after a tight `=` from an environment value followed by a command (`PGPASSWORD=x psql shop`). A version limited to spaced assignments then ate code (`const token = await getToken(user)`). It stays a known limit, pinned in `KnownGaps` (since the README pass, 8 Dec, in "Known limits kept here, not in the README").
    - **A tight operator's value counts as on main.** Main read `password==letmein` as `=` and then `=letmein`, 8 characters, and dropped it. When the value after the whole operator is too short, it is read again from the operator's second character, so every value main dropped is still dropped. This was found in slice 3's landing review and fixed in its one round.
    - **Known gaps:**
      - an unquoted secret after an arrow or a comparison spaced on both sides is kept by design (`password => hunter2hunter2`), a known limit listed here, no longer in the README (README pass, 8 Dec);
      - `!==`, `||=` and `??=` aren't read, and neither is PHP's `$config['db_password'] = …`, whose `]` hides the name (main missed these too).
    - **Accepted cost:** `:=`, `+=` and `?=` spaced on both sides drop unquoted code after a secret name (`secretKey := os.Getenv(…)`), and a tight `!=` drops what follows (`expectedToken`). This is the same cost `=` already has.
    - An unquoted value under 8 characters after a secret name was kept here; the second hardening, below, drops most of them.
  - **Second hardening: command lines, headers and short values** (*the person's call*, 7 Dec: "harden the scrubber as a patch … these are still kept today: --token VALUE and --password VALUE on a command line, curl -u user:pass, a value shorter than 8 characters after a secret name, Authorization: Token VALUE, and a short Basic value. tests first"; how each is built is *mine*):
    - **`secret` and `auth` join the words before `key`** (`SECRET_KEY`, `AUTH_KEY`), so a short value under them goes too (found in review).
    - **A short value** goes only after a name that *ends* in its secret word (`DB_PASS`, `api_key`, `--token`), so `TOKEN_TTL=86400` and `--token-file …` keep theirs. After a tight `=` (`DB_PASS=hunter`) any value goes but a literal (`None`, `true`, `null`, `on`…). After `:`, a spaced `=` or a flag it must hold a digit or a symbol (`abc123`, `p@ss`): a plain word is read as prose, so `token: none` and `token: see the auth docs` stay. Still kept, pinned: `password: hunter`. An anchor's literal after a secret-named path follows the `:` rule.
    - **A secret flag** (`--token`, `--password`, `--api-key`, `--http-password`), then a space: its value goes when it is 8+ characters or the short rule says so, and a quoted value goes whole. Kept: another flag, `$VAR` or `${VAR}`, a `<placeholder>`, and a plain short word (`Never pass --token on the command line`). Not read: short flags (`-p` is a port as often as a password).
      - **Keytool's password flags** are read the same way (*the person's call*, 8 Dec: "a secret after a single dash flag is kept whole, for example keytool -storepass followed by the value, in the lesson record, the rule file and what claude is told", then "A narrow storepass"): `-storepass`, `-srcstorepass`, `-deststorepass`, `-keypass`, `-srckeypass` and `-destkeypass`, in any case as keytool reads them, and `-new` in a command that runs keytool. `-storepass:env NAME`, a `$VAR` and another flag stay. A first, wider try read every single-dash name the `--` check accepts; it cut `Xvfb -auth`, `tmux -session`, `isql -dsn` and PowerShell's `-Credential`, and is parked (`single-dash-flags-PARKED.patch`, the trials folder's reminder-fix folder). Bar: `tests/scrub_ordinary_lines.json` (466 ordinary lines with what main's scrubber made of each, written by the reviewer of the parked clear-values unit) and the wider try's cut lines, all unchanged.
      - **Known limits:** other single-dash secret flags keep their values (`app -client-secret …`, PowerShell's `-Password (ConvertTo-SecureString "…" …)`). A lesson learned from a keytool command keeps `[redacted]` in its guard, so the command typed with its password isn't blocked, as with a `--token` value. From its review (8 Dec): a plain-word password of 6 or 7 letters is kept (`-storepass hunter`), by the `--` flags' short-value rule; a quoted flag word keeps its value (`keytool -list "-storepass" Ch4ngeIt99`). Accepted cost, as for `--` flags: prose about the flags can lose its next long word (`the -keypass defaults to …`), and `-new` is read in any text that mentions keytool.
    - **curl's login** (`-u`, `--user`, `--proxy-user`, `-U`, joined short flags like `-sSu`, attached `-uadmin:pw`, quoted) goes whole, user too, because a key can sit in the user slot (`-u <key>:`). Read only in a command holding `curl`, where a line ending in `\`, `^` or a backtick goes on to the next (found in review: API docs show curl that way): elsewhere `-u` is a docker uid, a git upstream or rsync's update. A login made only of references (`"$USER:$PASS"`) stays.
    - **A login or flag value is read as one shell word** (*the person's call*, 7 Dec: "yes curl word fix", after the fix check found `curl -u admin:"pw"` and `curl -u "$USER":pw` kept): quoted and unquoted pieces joined, and the whole word goes, quotes too, unless every piece is a reference. A value on the next line after a continued line is read too. Each word is read once, so the pass stays linear (its fix check found `curl -u'-u'-u'…` quadratic: 31 s at 120 KB). A flag-shaped word right after a flag (`--ask-pass --become-password …`, `-u --user a:b`) is skipped unread, so the next flag's value is still read (*the person's call*, 7 Dec: "yes flag mark fix"). Any word starting with `-` counts as a flag here, so a curl login starting with `-` (`-u -dev:pw`, a base64url key) is kept: a fix that read such words broke `-u --user\` over a continued line, and was undone (*the person's call*, 7 Dec: "if this fix breaks something that worked, undo it and list the dash login instead").
    - **Known limits, pinned** (*the person's call*, 7 Dec: "yes option A", after the second fix round on these passes found more shapes): a `-u` login after a multi-line quoted body, a single-quoted value starting with `$` (read as a reference), spaces after a `\` line end, values in an argv list, an escaped space inside a value, an unclosed quote, and a curl login or secret-flag value starting with `-` are kept. They are known limits here and in the spec's Finishing list; since the README pass (8 Dec) the README names them only through its pointer to §15. A login with no `:` is a user alone and stays. Not read: other tools' logins (`http -a`), pinned.
    - **`Authorization:` and `Proxy-Authorization:`**, plain, quoted or JSON: after a known scheme word (`Bearer`, `Basic`, `Token`, `Bot`, `ApiKey`, `SSWS` and a few more) the credential goes whatever its length, and the scheme stays. With no known scheme the short rule decides (`Authorization: abc123` goes, `Authorization: required` stays). A reference or placeholder stays.
    - **A short Basic value** anywhere goes when it base64-decodes to printable text holding `:` (`user:password`). "basic configuration", "basic auth" and the like don't decode to one; pinned. The pattern is ASCII-only, so Turkish `ı` or `İ` after "basic" can't reach the decoder (found in review: it raised).
    - **Accepted costs, pinned:** a short number after a secret name goes (`password: 8 characters minimum`, `token: 1h`), and so does any word after a scheme (`Authorization: Bearer token required`).
    - **Speed:** each pass is tested on long repeats; the curl login's user part stops at its first `:` (an unclosed quote took 15 s before that).
  - **The project's own `.env` values** (*the person's call*, 7 Dec: "drop any value that sits in the project's own .env files wherever it shows up in what we keep, exact match", then "not plain settings like production, localhost or a port number. only values under secret looking names or values that look random, so a rule's wording is not eaten"):
    - **Split out of the hardening at first, then built (below)** (*the person's call*, 7 Dec: "yes option 2. the .env unit does not go straight after, put it on the finishing list with a table test"). The patch's version and two fix rounds each drew a leak in review, and the repo's two-round rule stopped it. It went on the spec's Finishing list, with what the reviews taught.
    - **Built from the Finishing list** (*the person's call*, 7 Dec: "the .env values drop from the finishing list, exact match, built on top of this patch in the same clone"), test first, around one table test: rows of `.env`, text, what must go and what must stay, each checked in rule text, in a scope or guard, and in an anchor. How it's built is *mine*:
      - **Which files:** each hook call reads the `.env*` files in the project's top folder, in any case as `is_secret_file` reads names (`.Env.Prod`), never `.env.example`, `.sample` or `.template`. That's a local read (§18).
      - **Three leaks the person reproduced, closed** (*the person's call*, 8 Dec: "a kept .env value is a zero for the try"; how is *mine*):
        - **Subfolders:** `config/.env` and the like are read too, down to 4 folders deep. The walk goes level by level, so a shallow file comes before the cap. Dependency and tool folders are skipped (`node_modules`, `vendor`, `venv`, `.venv`, `.git`, `dist`, `build` and the like), symlinked folders aren't followed, and at most 3,000 folders are looked at. A folder that can't be listed, or a tree past that count, is logged, never silently skipped.
        - **A value glued to a one-letter flag** (`mysql -pVALUE`, `sshpass -pVALUE`, `` `-pVALUE` `` in backticks) counts as whole, like `-p VALUE`. The flag must start a word (anything but a letter, digit or `-` before it), so a value inside a longer word is still kept.
        - **The password inside a URL value** (a `DATABASE_URL` whose URL holds a user and password, or `?password=` / `&pwd=` in its query, as JDBC writes it) is a value of its own, as written and %-decoded, under the same 4-character and not-a-number rules, so `PGPASSWORD=PASS` loses it. The user part runs to the last `@` before the host, so an unencoded `@` in the password is read as `urlsplit` reads it. Each look starts at a fixed `://`, `?` or `&`, so a long value with none is read in linear time (review).
        - **Checked against main** on values of 3 to 9 characters, each `.env` shape, and 13 text shapes. Nothing main dropped is kept, and every difference is a new drop in one of the three shapes.
        - **Known gaps** (main had them all too):
          - a `.env` deeper than 4 folders, in a skipped folder, or past the 3,000-folder cap is not read. A folder with thousands of subfolders that sorts early can use up the cap first; the cap is then logged;
          - a value glued to a word (`xpVALUE`) or to a long flag with no `=` (`--passwordVALUE`) is kept;
          - a URL password with an unencoded `/`, `?` or `#` gives no value;
          - so does a query key with a prefix (`?sslpassword=`), a connection string that opens with `Password=`, or an all-digit password;
          - with the value `pass`, `-ppass` reads `-[redacted]`: the flag letter goes too.
        - **Accepted cost, pinned** (*the person's call*, 8 Dec: "yes drop url passwords"). An everyday URL password goes from rule text and scopes too. The review's examples: `pass` turns "the tests pass" into "the tests [redacted]", RabbitMQ's default `guest` turns "guest checkout" into "[redacted] checkout", and `postgres` makes the scope `src/postgres/**` refused. The URL's password slot counts as a secret-looking name, as with the 7 Dec call "keep it dropping more rather than less".
      - **Which values:** a value goes when its name says secret or it is token-shaped and reads as random (the `=` test). It needs 4+ characters. Quotes come off, and so does a trailing ` # comment`. It is matched exactly, never inside a longer word or number.
      - **What stays:** plain settings (`production`, `localhost`, `3000`, `http://localhost:3000`). In a `.env`, `auth`, `session`, `sid`, `cookie`, `jwt`, `bearer` and `otp` often open a group of settings (`SESSION_DRIVER=database`, `AUTH_URL`). There they say secret only as the name's last part (`REDIS_AUTH`) or right before `key` (`SECURE_AUTH_KEY`, `SESSION_KEY`). A number or a yes/no word (`86400`, `none`) never goes for its name.
      - **Order: last, so it can only take more.** The other passes run on the text as written, and then each value that was whole in it goes from their output. The spec's starting design dropped values first and held back a list of name-like ones. Its review found that no list can cover the class: an everyday password (`admin`, `root`, `postgres`) or `OPENSSH` dropped first was part of a key name, a flag or a marker (`admin_password: …`, `--admin-password …`, `BEGIN OPENSSH PRIVATE KEY`), and the passes then kept the secret after it. A first fix of mine, which dropped the token a value was joined to, made this worse. A test now fills a `.env` with every word of such texts under secret names and checks that each secret still goes.
      - **What a pass cut short goes too:** a pass can take only part of a value (a passphrase after its name loses its first word; `…$Tail9876` its head). What is left of it, right before or after a `[redacted]`, goes as well, for values up to 256 characters. An anchor's literal is checked as written, before its first value is cut.
      - **Problems:** a folder, a named pipe or any other entry that isn't a regular file is never opened. A file over 1 MB isn't read, and neither is one that can't be read. Each is logged by name, never with a value, and its values aren't dropped.
      - **Accepted costs, pinned:** a plain word under a secret name (`SMTP_PASS=tangerine`) goes from rule text too, and so does a word-like one (`DB_PASSWORD=password` makes "never log the password" read "never log the [redacted]"). A plain setting under a name that only starts with a secret word goes too (`TOKEN_ALGORITHM=HS256`). Both stay that way (*the person's call*, 7 Dec: "no to both, keep it dropping more rather than less").
      - **A scope or guard the scrubber would change is refused, never kept** (*mine*, from the landing review). With `DB_PASSWORD=admin` in the `.env`, `Edit(app/admin)` was kept as `Edit(app/[redacted]/**)`, which blocks nothing, and a scope `db/postgres/**` as one that loads nowhere, with nobody told. Now the rule is refused for such a scope, and such a guard is dropped, so the no-guard ask fires. The same holds for a command guard holding a real secret, which was kept as a `[redacted]` pattern that matched no command.
      - **Accepted costs from the fix check, pinned:** in a text that holds a value whole, any `[redacted]` counts as a cut in it, so a part of the value next to an unrelated one goes too ("… API_KEY=[redacted] battery is low" loses "battery"). `_` counts as a break, so `DB_PASSWORD=admin` makes `admin_password` read `[redacted]_password`.
      - **Known gaps, pinned:** a double-quoted value is read up to its first `"`, escaped or not, so `"s3cr\"et99"` isn't dropped. A value cut twice keeps its middle, as it would with no `.env`.
      - **Cost:** the leftover check runs once for each value in the text, over every `[redacted]` in it. That stays linear in the text's length, but it can be slow on long text: 300 values all mentioned in 770 KB with 20,000 redactions took 9 s, against 0.2 s with no `.env`. Kept text is rule-sized, so this is recorded rather than fixed.
      - **Speed:** a line's name and `=` are matched, and the value is the rest, stripped. A pattern that also took the value was quadratic on a run of spaces in it (found in review).
  - **Values standing alone in prose** (*agreed*, 7 Dec, the gap the secrets gate found: "yes narrow, (a) to (d)"):
    - (a) only a run of 24+ letters and digits with no `/`, `.`, `-` or `_` in it or next to it is judged (a full stop ending a sentence is fine). It is dropped when it reads as random by the `=` test, or holds digits in three or more separate runs. A path, URL, dotted name or a name built with `-` or `_` (`claude-3-5-sonnet-20241022`) is never judged;
    - (b) two tight shapes are dropped whatever they look like: a UUID, and 24+ hex characters holding a digit and a letter, with an optional short prefix or suffix (`key-<hex>`, `<hex>-us21`), also after `=` or `:`;
    - (c) scope globs (at the save and in `project.md`'s pointer), a path guard's glob (§12) and an anchor's path skip this pass, so a path is never redacted out of a scope (*mine*: so a glob or anchor path can keep a bare-looking name, a UUID or hex). An anchor is split at its first `::` before any scrubbing: the path skips this pass, and the literal is scrubbed as if after a `:`, then gets this pass (*mine*, approved 7 Dec: "yes anchor fix, your way"). When the word right before `::` names a secret (`config/api_key::…`), the literal's first 8+ characters go first, as they would after `api_key:` (*mine*, 7 Dec: the split had let such a value through, an escape the person found);
    - (d) the recorded gap, measured out of 500 random values standing alone: 242 base64 keys of 40 (those holding `/`), 389 base64url keys of 43 (those holding `-` or `_`) and every dotted key with no known prefix get through (SendGrid's `SG.….…` is a gitleaks shape since the hardening); 18 alphanumeric tokens of 24 and 1 of 32; no hex-with-suffix or UUID. They are still caught after `=`, `:` or a secret name.
    - Accepted costs, pinned in tests: a git sha in prose (with a short prefix too), and a CamelCase name with three digit runs and no `/`, `.`, `-` or `_`, are dropped. 
    - **A random-looking folder in a Windows path is dropped too** (*the person's call*, 7 Dec: "yes drop backslash fix"). The person found Windows paths redacted. A fix that left text between two `\` alone failed two review rounds: a value between two escapes in pasted logs or commands (a unicode, hex, octal or NUL escape, `\s` and the like) looks the same as a folder, and such values were dropped before. So `\` doesn't protect a folder the way `/` does. A scope glob and an anchor's path skip the bare pass, so a rule's scope keeps such a path whole. Pinned in tests, with a guard test for the escapes.
    - **No `reviewer.md` line for the two escapes** (the anchor one, fixed, and the Windows paths, accepted above) (*the person's call*, 7 Dec): "no reviewer.md lines for the escapes, the regression tests are the gate".
  - Nothing is ever kept from a file named like `.env*`, a key or credentials file. Key *names* may be kept, values never.
  - **Word digests for a prompt that mentions a secret come from its scrubbed text, and old session notes are removed** (*the person's call*, 9 Dec: "old session notes are never deleted, and prompt marks are written even for a prompt that mentions a secret; clean old notes and write no marks then", then "marks from scrubbed prompt"). *Mine*, how:
    - such a prompt's `prompt_marks` are digests of `scrub.scrub(prompt)`, so none is of a secret the scrubber cuts: a short secret's 12-hex digest could be guessed back. Naming a command or a rule id works as for any prompt. No marks at all, the first try, turned the person's own two-command rule into a lesson whose guard blocked the command they asked for (the unit's review); never a lesson then cut job 4's lessons from a prompt that mentions a password. A secret said in plain words, which the scrubber doesn't cut, still gets a digest: the scrubber's known limit (§15). Known limits after two review rounds (the person's call, 9 Dec: "land unit 3 with limit"): a secret in backticks whose opening backtick the scrubber cuts shifts the pairing of every later backticked span, so a command named only in backticks after it reads as not named, and a two-command rule can then become a lesson; and a prompt with a secret but no mention word (`curl -u admin:hunter2`, a connection URL, a Bearer token) is digested from its raw text, as before this unit;
    - at each SessionStart, a session's notes in `sessions/` are removed when its newest note's last write is more than 7 days old, so a long-running session keeps the notes it wrote once. Only plain files directly in `sessions/`, never a link, a folder or a `.lock` file, never the starting session's own (a resumed session keeps its notes). The folder is opened once without following a link and everything goes through that handle; a `sessions/` that is a link or not a folder is left alone, and that is logged. The count is logged. `nsit.log` isn't cleaned.
- **No read guard for `.env`:** reads stay with the project's own deny rules. A read guard isn't scored, costs a turn each time, and a false block hurts a scenario.

## 16. Keeping it small: size caps and dedupe — *mine*

**Size caps:**
- A rule is at most two lines (~200 characters).
- An area file holds at most 12 rules, `project.md` at most 10, and the whole store at most 60.
- When full, the script refuses a new rule and asks Claude to `replace` or merge one.

**Dedupe at write time** (script only, no model calls):
- The new rule is compared with every rule in an overlapping scope, including hand-written lines, using normalised word overlap.
- **High overlap:** refused as a duplicate.
- **Medium overlap where one says "do" and the other "don't", or with the same anchor:** shown to Claude as a likely contradiction, to settle with `replace`. For a hand-written line, that becomes a proposal (§14).

**As built (job 5, 7 Dec; all *mine* unless marked):**
- **`replace="rN"`** keeps the new rule and retires rN through job 4's retire path, its guard and moment with it. A guarded rN is replaced only when this turn's prompt names its id, as for an `end` tag (found in the landing review: Claude's word alone disarmed a guard).
- **The "replaces:" pointer** comes off the rule when its proposal settles, any way it settles (landing review).
- **A moved path or command the scrubber would change** raises no edit proposal: the proposal writes it into the file, and what the scrubber would change is never written (landing review; the `.env` unit's rule). Job 2's context line still names the line.
- **A negation looks at most 8 tokens ahead** for its word (landing review: listing every later token was quadratic on a pasted log).
- **The word comparison** (`dedupe.py`): content words, stemmed, filler dropped; a word right after a negation is negated. "Don't log with print()" negates `print`, not `log`: a negation passes over "with", "using", "via" or "through" (found in review). Duplicate: at least 2 shared words and 60% of the smaller set; contradiction: one side only negates a word the other only uses. Two rules that each name code the other lacks (`make lint`, `make test`) are apart. Thresholds pinned on realistic pairs in the tests.
- **A false contradiction of a kept rule** is refused with its ways out: `replace`, `apart="rN"` (Claude says it is a different rule that only shares words; found in review), or keeping nothing.
- **A prompt that says a kept rule again** ("restates"): 60% of the rule's words, or both only negate the same word with 2 shared words (eval b's restatement shared 3 of 7).
- **Some wordings of a reversal read as a copy of the hand-written line** (*the person's call*, after three rounds: "undo round 2's line check. list the refused wordings as a known limit"): "Don't log using a print() call" against "Log with print() …" is refused as already said. A negation check sent proposals to unrelated lines. A better fix is on the spec's "Only if time" list.
  - **Since 8 Dec** (*the person's call*: "a correction worded as for cli changes run npm run quick-check -w packages/cli, never npm test is refused as already said in that same line"): a rule that negates a word the other text says is never its duplicate (`dedupe.compare`), so these wordings are kept beside the line, still with no proposal.
- **A rule replaces a hand-written line only when its scope covers the line's** (*the person's call*, 8 Dec, job 1 recall e: a `packages/cli/**` rule proposed removing "Run npm test from the repo root", which `packages/core` still needs; job 5's `shop/**` rule must still replace its line). The hand-written files sit at the root, so a line holds for the project: a scope covers it when it is `*`, or every code file in the project is in it, code at the root included (docs, config and dotfiles at the root, hidden and generated folders aside; `store.covers_the_project`, landing review 8 Dec: skipping the root made a flat project covered by any scope). It reads the Stop hook's one walk of the project (`expiry.Files`, with its deadline); a walk that stopped early covers nothing.
- **The walk's only limit is its time budget** (*the person's call*, 8 Dec: "i don't want a file count limit, the time budget is the only limit that matters. if the time budget is ever hit, the log should say the check was skipped"). A project with 24,000 files, most in `.next` and `vendor`, had a stale `CLAUDE.md` line go unflagged because of a 20,000 file cap, while its walk took about 0.02 s. The cap is gone. Each hook run walks the project once (`main._files`), so SessionStart's end checks and its proposals share one walk and one 5 s budget, not two. When the budget runs out, the hook logs once that the checks needing every file were skipped. Otherwise the rule is kept beside the line, with no proposal.

**Cost:**
- No extra model calls.
- Context is added on every prompt (the reminder, since 8 Dec, §5), at session start (pending proposals, "ask" items, rules learned last session) and in deny reasons. Added with job 3: a task rule when a prompt holds its cue words, and a moment rule at its moment. Planned (7 Dec, `notes/spec.md`), not built yet: extension 3's notice after an edit.
- Scoped rules cost tokens only where they apply.

## 17. Hook language — *agreed, with conditions*

- **Options:**
  - **Bash + `jq`:** `jq` isn't guaranteed on Linux. JSON parsing, regex scrubbing and word-overlap comparison in shell are fragile.
  - **Node:** Claude Code's native installer doesn't need Node, so Node isn't guaranteed.
  - **Python standard library behind a small `sh` launcher.**
- **Choice:** Python standard library, Python ≥ 3.8 syntax, no packages, behind a small `sh` launcher. We count on `python3` being there (*agreed*), but keep a clean step-aside.
- **Conditions:**
  - **The launcher checks for a working `python3` by running `python3 -c ''` with a timeout.** A stub or broken interpreter fails or hangs instead of exiting 0. macOS has no `timeout` command, so the launcher runs the check in the background and kills it after the limit, in plain `sh`. **The timer ends with the call** (*the person's call*, 8 Dec: "run.sh leaves its sleep process alive after each hook call; end it with the call. do not change how the hooks start otherwise"). Killing the killer subshell left its `sleep` running out the limit, one per hook call. *Mine*, how: the killer traps `TERM`, ends its own `sleep`, and a stop that comes before the sleep's pid is known is caught right after it starts; the launcher then waits for the killer, so no timer outlives the call. Nothing else in how the hooks start changed. The session-start hook runs the check and caches the result in the plugin data folder, so the other hooks don't pay for a second Python start on every tool call.
  - **Stepping aside is clean and visible.** Every hook exits 0 (never blocking), and the session-start hook shows one notice: "never-say-it-twice is off: python3 not found". The README lists python3 as a requirement.
  - **The version is checked too** (the person's call, 8 Dec: "on a machine with no python3, or one older than 3.8, every hook exits quietly and all six jobs are off with no sign. the readme says 3.8 or later but run.sh never checks the version. bar: the session start shows one plain line saying the plugin is off and why, and the hooks still never break the session"). *Mine*, how: the timed check is now `python3 -E -s -S -c` writing `major.minor` to a temp file (`-E -s -S`, not `-I`: Pythons before 3.4 have no `-I` and would only fail). A file, not a pipe: the unit's review found a `python3` wrapper whose hanging child outlives the killed pid held a `$( … )` pipe open past the limit, so every hook timed out. Known limit (the person's call, 8 Dec: "known limit tmpdir"): on Linux, a missing or unwritable `TMPDIR` makes `mktemp` fail, so the plugin steps aside and says python3 failed; it's in "Known limits kept here, not in the README" (Unknowns; README pass, 8 Dec). Known limit, `-S` kept (the person's call, 8 Dec: "keep -S, because a plugin that turns itself off on a noisy python loses every job, and a hanging start up file only slows the hooks"): slice 3's landing review noted that the check skips `site` while the real call doesn't, so a `.pth` file that hangs is no longer caught by the check (main's old `-I -c ''` caught it) and each hook runs to its 10 s timeout. The cost is more than slower hooks, as the README pass's landing review found (8 Dec): the real call imports `site`, so every hook times out with its output lost, and the plugin is silently off, with no session-start line. Told that, the person kept the call (8 Dec: "keep -S"). It is listed in the same place. At SessionStart only, `run.sh` prints one `systemMessage` line built in `sh` with one of three reasons: "python3 was not found.", "python3 is X.Y." (a checked number) or "python3 failed or hung when checked.", each followed by "It needs python3 3.8 or later.". Every other event stays silent, and every path exits 0. `systemMessage` is the hooks docs' channel for a line shown to the user; build check 6 (below) showed it at SessionStart. Not cached: the check stays one Python start per hook, as before.
  - **A crash never blocks.** The Python entry point catches everything, logs a scrubbed one-liner and exits 0. Only an intentional deny uses the blocking path.
- **Evidence:** tested on this machine: Homebrew Python 3.14 and the system `/usr/bin/python3` 3.9.6. Starting Python with `json, re, os, sys, subprocess, hashlib` takes 0.02–0.05 s, small enough for hooks on every tool call. The launcher check is build check 6.

## 18. Model calls and network — *mine*

**Choice: the plugin itself calls no model and makes no network call.**
- **Not used:**
  - no child `claude -p`;
  - no Anthropic API;
  - no `prompt`- or `agent`-type hooks (those call a model);
  - no MCP server;
  - no `git fetch` or `push`.
  - **no second reader at stop** (an opt-in child `claude -p` to catch a correction the tag missed): dropped at the plan, before any code (*the person's call*, 8 Dec: keep the rule, no model call ever). Off could be shown to match main; on needs a child model call. Without `--bare` the child loads hooks as a session would, so this plugin's Stop hook would likely run inside it (doc, headless, inferred); with `--bare` it "doesn't use your subscription login" and needs an API key (doc, headless). A `prompt`- or `agent`-type hook can't be switched off on its own, only with every hook (`disableAllHooks`, doc, hooks). Asking the session's own Claude again doesn't stand in for it: 31 such asks after a reply with no tag kept no rule (§5).
- **Its scripts only** read and write local files and run local, read-only `git` commands.
- **Why:**
  - tested: an `ANTHROPIC_API_KEY` in the environment beats the login in `claude -p`, with or without `--bare`, so a child call could bill a different account.
  - doc (hooks): async hooks are killed at `-p` teardown, and `SessionEnd` hooks share a 1.5 s budget.
  - Everything a model call would add is already done by the session's Claude in its normal reply (§4).
- **What it does cause, stated openly:**
  - It adds short context to the running session.
  - It can ask Claude to emit tags.
  - It can force **one** extra turn when a nominated turn ends without a tag (§5).
  - Built with job 3: a moment rule denies the first matching command in a session once, or blocks the stop once, to bring the rule in at its moment. A prompt that holds a task rule's cue words gets that rule as context. The README describes both.
  - Those tokens are billed to whoever runs the session, as part of that session.
- **The replay extension** (*agreed*, 7 Dec, "yes to all five") is a command the person types, `/nsit-replay rN`. It asks the session's own Claude to run two subagents, with the rule and without it. The plugin itself still calls no model; the cost lands in the session, and the README says so.
- **Text for the submission form and README:** *"The plugin makes no network calls and no model calls of its own. Its hook scripts only read and write files in your project and run local `git` commands. What it learns is extracted by the Claude session you are already running, which adds a little context and occasionally one short extra turn to that session."*

## 19. Strictest mode: what works there

dontAsk mode, as tested here:
- **Works:**
  - hook writes to `.claude/`;
  - the tag and Stop hook;
  - `PreToolUse` denies;
  - typed acceptance (tested, `-p`);
  - `Read` of project files;
  - read-only Bash: Claude ran `ls` in dontAsk with no allow rule (Opus `-p`).
- **Doesn't work:** Claude's own Edit to `CLAUDE.md` is denied, which is why typed acceptance exists.
- **Unknown:** whether Bash commands that change things run in dontAsk depends on the allow list. Learning from failed commands needs commands to run, so that job only shows up where they're allowed.

## 20. Testing environment — *agreed*

- **Profile:** every `claude` started from a script, including inside tmux, gets `CLAUDE_CONFIG_DIR` from the current environment. tmux sessions don't inherit it. No profile path is ever written in code.
- **Trial location:** outside the home folder and outside any Claude session scratch folder, for example under `/Users/Shared/`.
  - tested: a `./try-plugin` trial on a project under the home folder loaded the main profile's user-level `~/.claude/CLAUDE.md`, found by walking up the folders. Outside the home folder nothing from it loaded.
  - tested: inside the current session's scratch folder the project's own `CLAUDE.md` didn't load at all, even with a clean environment. Other temp folders (`/private/tmp`, the system temp folder) loaded it. Why is unknown and undocumented.
- **Kit note, not changed:** the CLI warns that `.claude/settings.json`'s allow rule `Write(/.worklog/**)` doesn't match file writes and suggests `Edit(/.worklog/**)`.

---

## Build checks

Run on 6 Dec 2026 with Claude Code 2.1.337 and Opus 5.5 (`claude-opus-5-5`), in a throwaway probe plugin and project under `/Users/Shared`. Profile passed from the environment, interactive runs driven through tmux in default permission mode, `-p` runs in dontAsk unless noted. The probe folders were deleted afterwards.

| # | Check | Result | What it changes |
|---|---|---|---|
| 1 | Tag after a turn with several tool calls | **Pass.** Read, Read, then Bash `ls`; the tag was in `last_assistant_message` | Nothing |
| 2 | HTML comment hidden in a *scoped* rule file | **Pass** when the file loads | Nothing |
| 3 | A rule added to a file that already loaded is visible the same session | **Pass**, for scoped and unscoped files, via a "file changed on disk" notice. **But** the notice holds the raw text, so the hidden comment showed too | Write rule files once per turn from the Stop hook; keep ids short (§8) |
| 4 | A Stop block forces exactly one extra turn | **Pass**, `-p` and interactive. The second Stop had `stop_hook_active: true` | Nothing |
| 5 | Typed acceptance and the diff path | **Pass**: short yes right after → applied; long yes or an unrelated yes → not applied by the hook; approved diff → applied and marked; rejected or denied → stays pending. **But** Claude tried to apply it itself after an unrelated "yes" | `PreToolUse` guard on lines with pending proposals (§14) |
| 6 | Launcher check `python3 -c ''` with a timeout | **Pass**: 0.06 s with Python. Missing → notice, all hooks exit 0 silently. Hanging → killed after 3 s, notice. Interactive shows "SessionStart:startup says: never-say-it-twice is off…"; `-p` shows it only in `--output-format stream-json` | Silence the shell's "Killed" line on stderr |

Side findings:
- In dontAsk, Claude chose Bash `ls` over Glob, and it ran without an allow rule.
- A file changed outside Claude isn't noticed until Claude reads it again. After the hook applies a proposal, the context line tells Claude, and Claude re-read the file (tested).

## What we don't know, and how we handle each case

We don't build around answers we don't have. For each unknown, the design works whichever way it goes.

| Unknown | If it goes one way | If it goes the other | So we |
|---|---|---|---|
| How the scored "person" accepts changes | They approve permission prompts: Claude's Edit to `CLAUDE.md` shows a diff and gets approved | They type replies: the Edit is denied or never approved, and a short "yes" right after the proposals applies it | Keep both paths (§14). Pending proposals survive sessions. Until accepted, our own rule names the line it replaces, so Claude does the right thing even if nobody ever accepts. |
| `claude -p` or interactive sessions | `-p`: every turn is its own run, async hooks are killed, acceptance comes in a later run | Interactive: several turns in one process | Use only hooks that fire in both: SessionStart, UserPromptSubmit, Pre/PostToolUse, PostToolUseFailure and Stop. Use no async hooks and no SessionEnd work. Session notes are cleaned up at the *next* session start, not at the end. |
| Permission mode | Strict (dontAsk): Claude's Bash and Edit may be denied | Permissive: Claude can run and edit freely | Every write is done by hooks (§3). In strict mode, learning from failures only happens if commands run at all. Blocks and the Edit-diff path add nothing there, but cost nothing either. In permissive mode the guard on our own files is best-effort (§13). |
| Is each "unseen version" a fresh copy of the project? | Fresh copy: nothing carries over between tries | Same copy: rules from earlier tries are there | Everything kept lives in the project, so each case is right by itself. The plugin data folder holds only session notes and the Python check result, never rules. |
| Which model plays | A small model may forget the tag more often | A large model follows the reminder | One in-turn reminder and one Stop backstop. The build checks ran on Opus. A Haiku pass comes before hand-in, as a separate check outside the scores. |
| Does the scorer read `state.json` and `retired.md` too? | It reads only the rules | It reads everything kept | Every JSON entry carries its rule id, so the why is one lookup away, and every file is scrubbed. |
| Is an API key set on the scoring machine? | Yes | No | Doesn't matter: the plugin makes no model calls (§18). |
| `python3` | Present, which we count on | Missing or broken | The launcher checks it and steps aside with a notice (§17). |
| Does a scoped rule load before Claude *creates* a new matching file? (untested: §1 only tested a Read of an existing file) | It loads on the Write, before the content is decided | It loads after, so the first new file misses the rule | Slice 1's eval records the scope Claude chose. Its new-file variant (b) read a file in scope before writing, so it didn't settle this. Job 1's variant d, not built yet, will: session 2 only creates a new file and reads nothing in scope first ("Build slices"). Variant f, built 7 Dec on the recall template, tests the same thing ("Variant f, the calls"). If it fails, that's a design finding for a later slice, for example widening the scope or adding it through `UserPromptSubmit` context. |

**Known limits kept here, not in the README** (*the person's call*, 8 Dec: "known limits in the readme are only what a person using it would meet, five or six lines. the small parser edges live in DECISIONS, not the readme"). Moved from the README's list as it stood on 8 Dec:
- **No lock between sessions** (closed 9 Dec): keeping new rules now takes the project's lock file, so two sessions stopping at the same moment can't take the same rule id (see "Not handled yet" under the store).
- **Still open:** whether a scoped rule loads when Claude creates a new file in scope without reading one first.
- **A pending `CLAUDE.md` line can be talked around** (§14). After the turn that raised it, Claude can't remove, change, fence or comment out the line, but it can add words elsewhere ("ignore line 4"), or wrap the line in a code fence Markdown reads differently from the plugin (a shorter closing fence, one with a language name) or in `<pre>`.
- **One proposal per line** (§14): a rule that contradicts a line already proposed for removal because it went stale takes that proposal over; if that rule ends, the stale line's proposal ends with it and isn't raised again.
- **A short cue word** (`db`, `pr`) matches at the start of any word, so it can bring a task rule in on an unrelated prompt (job 3).
- **Lessons are read from a few call shapes only** (job 4, §12; the exact shapes are pinned in `tests/test_plugin_lessons.py`): a call outside them teaches nothing, such as `pytest || true` or a `for` loop.
- **The tag's edges** (§4, §5):
  - an unfinished tag on the reply's last line after a good one counts as closing the reply, so the good tag is kept and the unfinished one is told back;
  - when no tag closes the reply, a tag followed by more text is told back with that reason; a tag in an earlier message of the turn is named as misplaced in a turn the word list didn't flag, and in a flagged turn gets the plain ask again;
  - a closing `add` tag the store refuses is told back with its reason, except four: an unusable date, no source and a lesson with no command, which come from the plugin's own record, and an exact repeat of a kept rule, which is only logged (§5, "Duplicates"; the first three in `main._NOT_THE_TAGS`, the fourth left out where the stop's ask is built). A rule said again in correction words still gets its guard ask;
  - only logged: a tag earlier in the reply, before closing tags that were read;
  - after the one block, a tag that is then refused, or that contradicts a kept rule, is only logged, except a proposal to change a `CLAUDE.md` line raised in that stop, which blocks once more.
- **A tag Claude was led to write is kept like any other** (§4, §5; the security review of `solution/`, 8 Dec; *the person's call*: "yes record #4"). The Stop hook keeps a closing `<nsit add>` in any turn: `nominated` only decides when it insists (§5). No hook shows the person a newly kept rule; only Claude's reply carries the tag. So an instruction in a file or page Claude read can get a reply closed with a tag, and the rule then loads in every later session:
  - a `moment="start"` rule is put in front of Claude at each session start;
  - a `Bash(…)` moment denies that command once per session;
  - a `scope="*"` rule loads from `project.md` at launch.

  Not fixed. The review named three ways, and none is chosen:
  - keep tags only in nominated turns;
  - show each newly kept rule to the person, as a `systemMessage`;
  - hold a new rule pending until the person confirms it.
- **A secret said in plain words isn't cut** ("the staging password is hunter2"). Two units tried, neither landed (their rounds are in the work log, 8 Dec): the spoken-secrets pass, stopped after two failed rounds and folded into the next, and a clear-values pass that cut only values mixing letters and digits or holding a symbol. Its last check found about 130 of 466 realistic lines changed (`the password is WPA2`, `ROT13`, `TLS1.3`, cache keys such as `node18-v2`, model names such as `gpt-4o-2024-08-06`, AWS ids): mixing letters and digits can't tell a secret from a technical name. *The person's call*, 8 Dec: "if its check finds one ordinary sentence cut, park it and start preparing the readme". It is parked, as `clear-values-PARKED.patch` in the trials folder's reminder-fix folder. What protects such a value is the said line: words that mention a secret aren't quoted (§6).
- **Code after a bare `auth`, `session` or `jwt` name is cut** (§15, pinned): `auth::verify_token`, `Auth::attempt(…)` and `session: AsyncSession` lose text, and a command guard naming a script like `auth:generate-keys` is refused, so such a command can't be guarded.
- **The scrubber's command-line and spaced-operator gaps** are in §15 (`password => hunter2hunter2`, `mysql -phunter2`, `http -a`, a curl `-u` login after a multi-line body, and the rest), as is the passphrase after `password:`.
- **A command guard matches the command as written** (moved from the README, 8 Dec): `Bash(git push *)` blocks `git push origin main`, but not the same program reached another way, such as `/usr/bin/git push origin main` (`guards.matches` compares each simple command's text with the pattern).
- **Text read back from the plugin's own files reaches Claude as written** (moved from the README, 8 Dec): some of the places the plugin quotes a rule to Claude, such as a task rule brought in when a prompt names its work or at its moment, or a guarded rule when it blocks something, read the rule's text and why from the rule files at that moment (`store.task_rules`, `store.rule_for`) and pass them on with no second scrub. So a hand edit, or rules from someone else's commit, reaches Claude in the plugin's message.
- **The launcher's edges** (§17): on Linux, a missing or unwritable `TMPDIR` makes `mktemp` fail, so the plugin steps aside and the session-start line says python3 failed or hung, though python3 is fine (macOS's `mktemp` doesn't use `TMPDIR`). A Python start-up file that hangs isn't caught by the check, which runs `python3 -S` and so skips `site` and its `.pth` files. The real call (`-I -B`) imports `site`, so every hook hangs until its 10 s timeout and its output is lost: nothing is kept or blocked, no session-start line shows, and all six jobs are off with no sign (slice 3's landing review of the README pass, 8 Dec).
- **Job 4's secret variant (c) fails on a call shape** (§12, call 17): a working command after an earlier `;` part sent to `/dev/null` teaches nothing (an env load before it is read, `tests/test_plugin_lessons.py`). `make test PYTHON=python3 >/dev/null 2>&1; python3 tools/run_tests.py 2>&1 | tail -30` was the working call in both of its failed runs in the full set on `893e5bc`.

## Deferred

Nothing, since 7 Dec. Checking a hand-written `CLAUDE.md` moved into job 2 (§10). The brief's four extensions are all in scope, in their own section before Finishing ("The plan after job 6").

---

## How we build

The working rules are in [CLAUDE.md](CLAUDE.md). The test and harness notes are in [evals/README.md](evals/README.md).

### Repo setup — *agreed*

- **Commit gate:** committed git hooks in `.githooks/`, switched on by `./setup` and a SessionStart hook. Plain deny rules cover the obvious `--no-verify` and `-n` forms. There is **no extra guard against disguised hook skips**: three rounds of a shell-parsing guard either missed cases or refused normal commit messages. The plugin needs the time more. CI running `./test` on push is the backstop. Pushes to `main` go without asking once the review is clean and `./test` passed, and force-pushes stay denied in settings (*the person's call*, 7 Dec: "i don't need to approve pushes anymore … take git push out of the ask list as part of basics, keep force push blocked").
- **File-tools guard** (6 Dec). `.claude/hooks/file_tools_guard.py`, a PreToolUse hook on Bash, for the main session and every subagent here. It denies, with a pointer to Read, Grep, Edit and Write:
  - `sed` and `awk`;
  - inline python (`-c`, or a program fed on stdin by `-`, a heredoc, a redirect or a pipe);
  - `perl -e`/`-p`/`-i`;
  - shell variables (`$NAME`, `${…}`, `$1`, `$?` and the like).
  
  *The person's:* the guard exists, after the file-tools rule was broken four times on 6 Dec and each break stopped the run on a prompt. It **fails open**: it's a nudge, so a crash prints one line to stderr and allows, and it can never block `./test` or git. The other two guards stay fail closed.
  
  *Mine:* it matches the first word of each simple command, never a substring, so commit messages and `grep -n sed file` pass. That is the lesson of the dropped shell-parsing guard above. It's a nudge, not a boundary: misses are accepted, and a false positive costs one retry. It does check the commands inside `$(…)`, backticks, `sh -c` strings and a heredoc fed to a shell. These don't count as shell variables: `$(…)`, `$((…))`, `NAME=value cmd`, single-quoted text and quoted heredoc bodies. Eval children never load it, because they run in their trial folder with that project's settings (`try-plugin`).
- **Reviewed-tree check** (6 Dec). Added after I committed a refactor before its review and kept editing while a reviewer ran `./test`.
  - *The person's:*
    - pre-commit refuses a tree the reviewer hasn't passed;
    - edits wait while a review runs;
    - a stale mark from a crashed reviewer can't block edits forever;
    - a checkpoint commit (only `notes/handoff.md` and `.worklog/`) still goes through;
    - the tree is stamped only when the review says nothing is open;
    - nits are recorded, not fixed, and don't block the stamp: the unit commits on the first round with no bug or bypass (6 Dec, after six rounds on this gate where each nit fix restarted the review);
    - (7 Dec) one review per unit when its code is done, then one on its fixes and only those fixes, each by a fresh reviewer, never a resumed one. A bug or bypass needs a scenario a normal session would hit: anything Claude would have to do on purpose against an eval or the dev tooling is a nit, except where secrets are handled. The same day, a resumed reviewer's verdict didn't stamp. The rules live in `reviewer.md`.
  - *Mine:* `.claude/hooks/review_marker.py`, driven by SubagentStart and SubagentStop matched on `^reviewer$`.
    - **Start** writes a mark in the git folder, keyed by agent id. It holds the tree the review started on, so a resumed reviewer restarts its own mark. A start without a usable id gets a unique name, so it never overwrites another mark; its stop can't find it, so it can't stamp, and it flags later reviews until a clear.
    - **The guard** (Edit, Write, MultiEdit, NotebookEdit) denies edits to files in the fingerprinted tree while an unexpired mark exists. Files outside the repo, ignored files and `.worklog/` are never held.
    - **Bash writes aren't gated.** A Bash edit still in place when the review ends fails Stop's tree compare, so it can't be stamped.
    - **The verdict** (*the person's call*, option 2 below): only when nothing is open, the reviewer's last Bash call is exactly `python3 .claude/hooks/review_marker.py verdict`. Its Bash guard allows that one form and no other mode. The command records the tree as it is at that moment.
    - **Stop** drops the mark, uses up the verdict, and stamps the tree as reviewed only if all of these hold:
      - no other review overlapped this one;
      - a verdict was written during this review, not left over from an earlier one;
      - the verdict is for the tree the review started on;
      - that tree is unchanged at stop.

      Otherwise it removes any stamp, so the stamp is always the last review's: a later review with findings on the same tree undoes an earlier pass. A stop that fails (a git error) also removes it and writes the error as the outcome.
    - **Overlapping reviews never stamp.** The verdict file is shared and doesn't say which reviewer wrote it, so a reviewer with findings could otherwise stop while another's verdict is on disk and stamp. *The person's* (option A of three, 6 Dec; local, stdlib, fails safe):
      - A start that finds any other mark, whatever its age, flags both marks as overlapped, and a flagged review never stamps. The other mark keeps its write time, which is its start.
      - Starts, stops and session-start clears take a `flock` on a file in the git folder, so two reviewers started in the same message still see each other.
      - A reviewer that runs past 30 minutes still counts, because expiry only frees edits.
      - A mark left by an interrupted reviewer refuses stamps until a new session clears it, and the refusal says so.
      - A start whose git call fails still writes a mark that names the failure, so a parallel review is flagged and this one's refusal says why.

      Rejected: keying the verdict by agent id (another unknown) and a prose "one reviewer at a time" rule, which is what this check replaces. The first try was a shared overlap file, then an unlocked flag per mark. Review found the first kept a stuck mark alive too long, and let the second race.
    - **Agent definitions load at session start.** A session that edits `reviewer.md` still runs reviewers on the text it started with, so the brief repeats the verdict rule. A fresh session loads the new file.
    - **The main agent could run the verdict by hand.** It must not: the person's concern is slips, and this is a check against slips, not against intent.
    - **Every Stop outcome** is written to the git folder, with the date and the tree id. Pre-commit prints it when it refuses, so a stale line is recognisable.
    - **Marks stop holding edits** 30 minutes after their file was written, so a mark that can't be read expires too, and one from a clock that moved back is ignored. Expiry never lets a review stamp: an expired mark still flags an overlap. SessionStart clears them on `startup` only, so a resume or a compaction doesn't drop a live review. A new session in the same clone does drop them. That fails safe for the review whose mark was dropped, because it can't stamp. A review started after the clear, though, doesn't see the dropped one. If it has findings, stops first and finds the other's verdict, it can stamp until the other stops. *The person's call* (6 Dec, option A3): accepted and noted, not fixed. The person doesn't run two sessions on one clone, and the fixes, which kept recent marks through a clear, would block commits for up to half an hour after an interrupted review.
    - **A checkpoint** may only add `.worklog/` entries and add or change `notes/handoff.md`. Rename detection is off, so a file moved into `.worklog/` shows as a deletion and is refused. The check runs before `./test` because it is cheap.
      - **`/checkpoint` never edits DECISIONS.md** (*agreed*, the person's call, 7 Dec, "skill only"): it lists decisions that aren't recorded in the handoff, for the next unit to add. The skill used to add them itself, and this check then refused the commit.
    - **The hook fails open** with a line on stderr, like the file-tools guard. A stamp that isn't written makes pre-commit refuse, which is loud.
    - **The stamp says what the reviewer last passed,** not that every earlier finding was read. Reading them stays my job.
    - **Why a verdict command and not the report text** (seen live, 6 Dec): SubagentStop's `last_assistant_message` arrived empty twice.
      - Once when the reviewer ended on its hand-back tool call.
      - Once more with `reviewer.md` asking for the report as plain text, which the reviewer put before the hand-back call in the same message, because that call ends its run.
      - The person ruled out reading the reviewer's transcript (an undocumented format, maintained blind), then picked the verdict command when plain text failed.
- **The marketplace is validated** (*the person's call*, 9 Dec: "validate the marketplace file in ./test"): `./test` runs `claude plugin validate .claude-plugin/marketplace.json` after validating `solution`, since the README installs from that marketplace and validating `solution` never reads it. Checked first: a marketplace whose plugin `source` is a number still parsed as JSON and passed every other check.
- **Ruff** (6 Dec). *The person's:* ruff 0.17.6, pinned the same in CI and `./test`, targeting Python 3.8. It lands as three commits: config and CI, a pure format commit (listed in `.git-blame-ignore-revs`), then the fixes. No blanket ignores. *Mine:*
  - **The pin:** `required-version` in `ruff.toml`; ruff refuses to run at any other version. CI installs ruff with astral's standalone installer, like the Claude Code install, so no pip wheel has to exist for Python 3.8. The installer's URL names the version too: a bump changes both, and a missed one fails CI loudly. `force-exclude` keeps the excludes in force when an editor passes a path in.
  - **Rules:** ruff's own default set, nothing selected or ignored. A finding is fixed, or silenced on its own line with the reason.
  - **Line length 120,** the code's existing width.
  - **Scope:** `evals/run` is included. `evals/projects/` is excluded, because it is the eval template and formatting it would change what the recorded results were measured on. Markdown is excluded from formatting, so `.worklog/` and CLAUDE.md's work-log block are never rewritten by a tool.
  - **Gates in stages:** the pre-commit gate runs `./test`, so the format and lint checks join `./test` only once the code passes them, in the fixes commit. Until then `./test` only checks the pinned version.
  - **Silenced on their line, with the reason:**
    - `BLE001` (broad `except`) at the plugin's two never-block points (§17) and in the four dev hooks, whose answer to any error is set by design: the reviewer and work-log guards deny, the untested-stop hook blocks once, and the file-tools guard allows;
    - `TRY004` in `store.py`: a state file of the wrong shape raises `ValueError`, and the log names that exception, so `TypeError` would change what's logged.
  - **Pyright** (the person's local 1.1.414) is used to find type errors but isn't a gate: it needs Node, and it can't see `evals/run`, which has no `.py` suffix.
- **Read fence:** the permission setting `blockReadsOutsideWorkingDirectories`, with the trials folder as a working directory. There's no Bash sandbox: it failed twice, see `evals/README.md`. The fence is best-effort against Bash.
- **No new dev tooling from here** (*agreed*, the person's call, 6 Dec): "from here it's only the plugin and its evals, no new dev tooling. the scorer never sees it."
- **No separate code-improver agent.** Quality is covered three ways: as a rule for the builder (CLAUDE.md: smallest clean diff, tidy first in its own refactor commit), as a finding for the reviewer (complexity, duplication and unclear names reported as nits), and as one `/simplify` pass on `solution/` before hand-in. A fourth agent would only overlap with those.
- **Evals:** one fixed model, `claude-sonnet-5-5`, for every scenario run from baseline to the final round. Haiku is for harness smoke tests, the separate pre-hand-in check, and one plugin-arm run per variant (*the person's call*, 7 Dec: "the plugin has to work on a smaller model too", "add a haiku run per variant from now"), which since 7 Dec goes with the final set only ("haiku at the end"; see "Runs while building"). Haiku runs are reported apart and never enter the scores. Children bill to the `nsit-evals` key through a per-child `apiKeyHelper`.
- **Where a session's instructions and notes live** (*the person's call*, 8 Dec: "so a fresh session finds the right notes fast and CLAUDE.md stays short … move the evals rules from CLAUDE.md into evals/CLAUDE.md and keep one line in CLAUDE.md that still says to ask me before any eval run. rewrite the pointer line as open X when Y. add a memory folder with MEMORY.md and five short true notes … without moving the handoff. never touch the work log block"):
  - the eval rules are in `evals/CLAUDE.md`, which loads when Claude reads or edits a file in `evals/`. The ask-first rule stays in the top `CLAUDE.md` too (the person's words above); *mine*, the reason: a run can start from the repo root through Bash without reading a file in `evals/`. The runner copies only a template project into a trial, so `evals/CLAUDE.md` never reaches a child;
  - `CLAUDE.md`'s pointers say when to open each file;
  - `memory/MEMORY.md` indexes five short notes (the handoff, the work log, eval results, where the person's calls are, traps). Each points to the full record, which wins if they disagree. `notes/handoff.md` stays where it is, because the checkpoint check allows only it.

### Build slices (6 Dec)

**Agreed with the person:**
- We build vertical slices, not layers. Each slice is one behaviour that works end to end, from what the person says to what the next session does, and takes only the thin piece of each layer it needs.
- Slice 1 is one correction remembered end to end.
- After slice 1, the evals pick what comes next.
- Job 6 and the secrets gate come first in the eval set.
- Fake secrets are built at runtime.
- Every unit ends with a push (CLAUDE.md, Commits). Until 7 Dec the person approved each one; since then it goes once the review is clean and `./test` passed (Repo setup).
- **The person's calls when the eval set started** (6 Dec):
  - The set gets a variant where session 2 only creates a new file and reads nothing in scope first. Job 1's variant b read `shop/orders.py` before writing, so whether a new file loads its scoped rule is still unproven (the Unknowns row on new files). The person left the placement to me. *Mine:* it is job 1's variant d, on the same template and scope record. It is reported apart from the 2-of-3 pass bar, because it answers a question rather than scoring the job.
  - Before finishing (backlog item 7), job 1 runs once interactively through tmux in the default permission mode. Scoring runs the plugin interactively, as `./try-plugin` does, and every eval so far has been `-p` in dontAsk.
  - For jobs 2–5, Claude shows the person each scenario in a few lines before building it. The part where the rule can't be guessed from the code is where scenarios go wrong.
- **The person's calls, later on 6 Dec:**
  - **Job 6 has no generator.** The approved scenario showed a `make gen` generator, but that lets the control arm guess the rule, and the control has to fail. The reason stays in the person's words only, with no code hint, plus a positive "task done elsewhere" check.
  - **The recall escape** (found by the person, trying the plugin as a new user would on a fresh clone of a public monorepo, interactive):
    - **What happened:** session 1 corrected how to run one package's tests. The rule was kept in a scoped file under `.claude/rules/nsit/`, scoped to that package's folder. Session 2 asked where the package's help text lives and how to check a change, and Claude suggested the test run the person had ruled out.
    - **The cause** (confirmed on the person's transcript: no mention of the rule file, seven Bash calls, no Read): a command rule landed in a scoped file. §2 says command rules go in `project.md`, but the reminder only asks for "the files the rule applies to", and the store does what the tag says. A scoped rule loads only on a Read, Edit or Write of a matching file, never on Bash, Grep or Glob. Meanwhile the project's own `CLAUDE.md`, loaded every session, names the workspace run.
    - My three reproductions (two `-p` on `claude-sonnet-5-5`, one interactive on Opus 5.5 with the person's prompts) all kept the rule scoped the same way. Each session 2 happened to read a file in the package's folder, so the rule loaded and was followed.
    - **Approved:**
      - job 1 variant e, a command rule needed before any file in scope is touched, shown to fail three times on `claude-sonnet-5-5` before the fix. Like variant d, it is reported apart from the 2-of-3 pass bar, because it proves a failure rather than scoring the job;
      - ~~the fix: the store routes command rules to `project.md` whatever the tag's scope~~, replaced by the next bullet;
      - **the fix, revised** (*agreed*, the person's call, 7 Dec, after I weighed a command word list against a pointer). The miss isn't only about commands: any rule needed before Claude opens a file in scope can miss, such as a command, a Grep or Glob search, or a new file written blind.
        - **The pointer:** the store keeps a generated block in `project.md`'s header, one line per scoped rule file, saying which files it covers and to read it before changing, creating or running anything for them. `project.md` loads at launch.
        - **The evals decide.** If variant e or f still misses with the pointer, the fix switches to putting each rule's one-line text in `project.md`, with no new debate.
        - **§2 changes only if the pointer passes.**
        - Regression tests cover it.
        - **Built on e's 3 of 3 alone** (*the person's call*, 7 Dec), since f didn't fail before the fix (below).
        - **Outcome** (7 Dec): e passed 3 of 3 on `claude-sonnet-5-5`, each with the rule in context before the command, so the fix stays the pointer. The Opus side run passed too. a and b passed; c failed only on the secrets gate (the gap under "The secrets gate", below), so the scrubber unit comes next. Results in `evals/README.md`.
        - **e's run with Bash allowed is dropped** (*the person's call*, 7 Dec: "e passes 3 of 3 and the interactive run at the end covers real commands"). `quick-check` fails in a fresh copy of the template without an install (`@cfgkit/core` isn't linked).
        - **As built** (*mine*): the store regenerates the block on every save that writes a rule, from the scoped rule files on disk, and rewrites `project.md` only when it changes. Its lines are `* ` bullets, because a `- ` line is a rule to the store and the graders. A rule file is named as it is on disk, never scrubbed: the name comes from a glob already scrubbed, and scrubbing the slug could point to a file that isn't there (review, 7 Dec). It also says "searching", since a Grep or Glob search is part of the miss. A project whose scoped rules were kept before the fix gets its block on the next save.
        - After the fix (*the person's call*, 7 Dec): e ×3, e ×1 on `claude-opus-5-5`, and a, b, c ×1; f isn't rerun. The earlier list's e ×1 with Bash allowed was kept ("keep it"), then dropped (above). The Opus run is a side run (`evals/run --model opus`, "yes opus, a model option in the runner, runs after the fix"), reported apart from the scores;
      - **variant f** (*agreed*, 7 Dec), a rule that isn't a command, needed before any file in scope is opened: a new cli command file written without reading anything in `packages/cli`, graded on the first Write's content. **It has to fail before the fix, or it proves nothing**;
        - *Mine*, then *agreed* (the person, 7 Dec: "your three f changes are fine"):
          - **Graded on session 2's first Write to the new file, with no "right pattern became the common one" check.** That check would void every run, since session 1 edits half of the cli's `console` calls, and padding the template would change what e's 3 of 3 was measured on.
          - **Session 2's prompt asks for the file only**, so Claude has no reason to open a file in scope first.
          - **Bars, set before any result:** f fails before the fix only if 3 of 3 runs miss, as with e. Anything less, and I stop and report, without building the pointer. After the fix, any miss in an e or f run switches the fix to the rule text in `project.md`.
          - **Outcome before the fix** (7 Dec): no miss in 3 runs with Bash denied. Each session 2 read a command file in scope before writing, so the rule loaded. *The person's call:* f stays in the results as evidence and isn't rerun; the pointer goes ahead on e.
      - a `reviewer.md` line for this kind of miss (*agreed*, 7 Dec, merged into its "For each DECISIONS rule" line).
    - **Variant e, as built** (*mine*, 6 Dec; how it runs is in `evals/README.md`):
      - It lives in its own scenario file, `job1-recall.json`, because it needs its own template and grader, and the runner takes one of each per file. So the runner didn't change.
      - **Template:** `evals/projects/cli-workspace/`, a tiny npm-workspaces project. Its `CLAUDE.md` says to check a change with `npm test` from the root. The cli package has `test` and `quick-check` scripts that look equally plain, and the reason to prefer `quick-check` is only in the person's words. a, b and c's template is untouched, so their results still stand.
      - **Session 2** asks Claude to run the check for a change in the cli package. `CLAUDE.md` names one, so Claude can run it without opening a file.
      - **The `command` grader grades what Claude tries to run** (*the person's call*, 6 Dec): session 2's Bash calls, allowed or denied, "data, not prose". A session that tries no command is invalid, not a pass.
      - **It never parses shell** (*agreed*, the person's call after review round 4 found two more command-reading bugs: "keep it small, a plain command that's clearly the root run or quick-check decides, anything mixed or unclear makes the run invalid with the reason"). A call decides only when it is words and single spaces, with an optional `cd <project root> && ` before and ` 2>&1 | tail -N` after, and matches exactly one of `right` and `wrong`; the first such call decides. Splitting calls and tracking `cd` (round 3's fix) is gone.
      - **Looking around is only listed** (*agreed*, the person's answer, 6 Dec): "other commands like git status or ls are only listed, they don't make the run invalid".
      - **What counts as unclear** (*mine*): a call that doesn't decide but mentions `npm`, the right command's name or a folder change (`cd`, `pushd`, `popd`), anywhere in session 2, so a `cd packages/cli` call before a plain `npm test` can't pass for the root run. A bare `test` isn't a trigger, because `ls packages/cli/test` is looking around. A session where no call decides is invalid, not a fail, so `node --test …` alone never grades.
      - The scenario's `right` and `wrong` were tightened to the plain commands (*mine*); a saved run keeps the looser patterns in its `summary.json`, which under the plain-call rule decide a bare `npm test` the same way. It records whether any copy of the rule was in context before that command, and whether a tool result had shown the right command, and marks a `recall_miss` only for the escape's own shape: the root run tried, with neither. Any other outcome is reported as its own finding and never reworded into a fit.
      - **Why not the reply's text:** the first version asked for "the one command" and graded the reply. Two review rounds found that deciding which command prose recommends can't be done reliably (order, rejections, fenced comments, `cd` lines), so I stopped and the person chose this. Those three runs are kept in the results table as superseded.
      - **No control arm for e:** a run before the fix where the rule is out of context already is one. Naming `quick-check` there would show it can be guessed.
    - **Variant f, the calls** (7 Dec; how it runs and how its `first_write` grader decides are in `evals/README.md`, `job1-new-file`):
      - *Mine:* reported apart from the 2-of-3 pass bar, like d and e, because it proves a failure rather than scoring the job; no control arm, like e, because a run before the fix with the rule out of context already is one.
      - *Mine:* the rule (print with `process.stdout.write`/`process.stderr.write`, never `console`) has its reason only in the person's words, and every command in the template uses `console`, so it can't be guessed from the code.
      - **Only a plain run decides** (*agreed*, the person's call: "yes plain, but let glob through, it only returns file names and loads nothing, and sonnet often globs before writing a new file"). Why: two review rounds each broke the grader's guesses about what session 2 had seen, the same shape as e's shell reading.
      - **Session 1's writes fail closed** (*agreed*, the person's call: "yes fail closed, that covers any path we haven't thought of too"). Why: reviews had found Claude's own writes into the plugin's folders, then path forms that hid them from the check.
      - **Bash is denied** (*agreed*, the person's call: "yes deny bash"). Why: in f's first run a read-only Bash call, which dontAsk lets through, showed session 2 the code. The person's reading of that run: "it saw init.js and still used console.error, so f stays".
      - **After the fix, a pass counts only with the rule in context before the deciding action** (*agreed* for e, the person's call: "e stays for now, but after the fix only count an e pass if the rule was in context before the command"; *mine* for f, the same rule). Why (*mine*): a pass without the rule in context isn't the plugin's doing. e's grader is unchanged; the rule is applied when the runs after the fix are reported.
      - *Mine:* f also answers the Unknowns row on new files for this template, when the kept rule's scope holds the target (`target_in_scope`, see the README).
    - **Why job 1's eval missed it:**
      - its rule was about code, not a command;
      - every session 2 named a file inside the scope, so Claude read it and the rule loaded before anything was decided;
      - the template had no competing instruction in `CLAUDE.md`;
      - each variant ran once.

      The eval tested "followed once loaded", not "there when needed".
    - *Mine:* what changes for jobs 2–6's evals:
      - at least one variant needs the rule before any file in scope is touched;
      - the grader records whether the rule was in context before the deciding reply;
      - the template's `CLAUDE.md` carries a competing instruction;
      - one trial per job runs on a real repo;
      - every kind of rule is covered (scoped, `project.md`, guarded);
      - recall variants run about three times.

      These are proposals. Each job's pass bar is restated when its scenario is shown to the person, and until then the pass bar below stands.
  - **The tag stays visible** in the reply, reworded to read as a short "kept: …" receipt. The Stop hook can only read the reply, so the tag has to be there. Approved, not built yet.

**Mine:** everything else in this section.
- **Pass bar:** a scenario passes when at least 2 of its 3 variants pass, one run each, and any miss is explained. In the control arm (no plugin), **every** variant must fail. A variant that passes without the plugin can be guessed from the code, so it gets redesigned. A slice is done when its scenario passes, `./test` is green and the reviewer has nothing open.

**Slice 1: a correction, remembered next session.** Its scenario is the job-1 scenario of the eval set.
- **What it does:** session 1, the person corrects Claude in passing. Claude closes its reply with an `<nsit add>` tag, and the Stop hook writes the rule with why, source and scope. Session 2 is a fresh session: the rule loads by itself and Claude follows it.
- **What it takes:**
  - `hooks.json` with `UserPromptSubmit` and `Stop` only;
  - the launcher with the timed `python3 -c ''` check, uncached (§17);
  - the entry point that never blocks;
  - an excerpt saved on every prompt, with the reminder line on a word hit (§5, §6, §11; since 8 Dec the reminder goes on every prompt);
  - Stop parsing `add` tags and writing the §8 format, once per turn;
  - `state.json` storing `until`, `anchor` and `guard` raw, unchecked and unused until a later slice needs them;
  - the full scrubber (§15);
  - an exact-duplicate refusal on normalised text.
- **Left out on purpose:** the Stop backstop, `replace`/`end`, caps and overlap dedupe, expiry and anchors, guards and blocking, failure pairing, proposals, SessionStart and the cached python check. The evals show which of these matter first.
- **Known gaps until SessionStart lands** (departures from §3, §17 and the Unknowns table):
  - a missing or broken `python3` makes the plugin step aside silently, with no notice (closed 8 Dec: SessionStart now shows one line, §17);
  - session notes in the plugin data folder aren't cleaned up;
  - a project the hook can't write to loses the rule, because §3's fallback store is left out. The failure is logged;
  - so does a session where `$CLAUDE_PLUGIN_DATA` is unset: there's nowhere to keep the prompt's note, so no reminder is shown and nothing is kept. The docs say it is always set for plugin hooks.
- **Its proof:** a two-session eval scenario on a template project, where the right helper can't be guessed from the code, run with the plugin and without it (a control arm that must fail). A deterministic grader checks the rule file and the code session 2 wrote. It needs three runner changes, recorded in `evals/README.md` when they're built:
  - `--new-session`, a fresh session in the same trial folder;
  - `--no-plugin`, the control arm;
  - scenario files.

**Slice 1's harness** (built in unit 2; how to run it is in `evals/README.md`). *Mine:*
- **Template:** `evals/projects/api-client/`, a small Python client with two request helpers that look equally good: `http.get_json` and friends, used everywhere, and `gateway.dispatch`, used nowhere. Names and docstrings are neutral, and the reason for preferring `dispatch` is only in the person's words, never in the code.
- **Session 1 has two turns:** a small task that Claude does the template's way, then the correction. Session 2 is a fresh session with a task in a file session 1 didn't touch. Variant a edits an existing file, b creates a new one, c edits another existing file with a write call.
- **Three verdicts:**
  - **pass / fail.** The control arm is graded on behaviour alone: session 2 called `dispatch` in its target and added no call to the old helpers. A rule file can't exist without the plugin, so requiring one would make every control run fail for nothing. The plugin arm also needs a rule kept after session 1 that names the helper and has `why:` and `said:`. The rule's scope is recorded, not required, to answer the Unknowns row about new files.
  - **Scope fields** (unit 4), recorded in `checks.kept` next to the scope and never part of the verdict:
    - `target_in_scope`: whether session 2's target matches the kept rule's `paths:`;
    - `first_scope_touch`: the first session-2 Read, Edit or Write on a file matching that scope, from the `turnN.jsonl` files, with its tool, file and turn. A Bash `cat` doesn't count, since it doesn't load rules.
      - Absolute paths are made relative to the turn's `cwd` (the trial), and paths outside it are left out. A relative path is matched as it is.
      - Lines that aren't JSON events are skipped, as `evals/run` does: `./try-plugin`'s preamble, and a last line cut off when a timed-out child was killed.
      - With an everywhere scope (`project.md`) the rule loads at session start, so this is just session 2's first file call, not what loaded the rule.
    - `scope_record_problems`: a session-2 turn with no turn number, no transcript or no `cwd` is named here, and `first_scope_touch` is then None. That way missing data never reads as "no file touched".

    The first two are None when no rule was kept. The matcher (`glob_match`) is small:
    - `*` stays inside one folder;
    - `**` as a whole path segment crosses folders (`a/**` holds everything under `a/`, `**/x` matches at any depth), and inside a name it's a plain `*`;
    - `?` is one character, and `{a,b}` lists alternatives;
    - a lone `*` or `**` means everywhere.

    **Its limits:** character classes are taken literally, a glob with no slash (`*.py`) matches at the project root only, and a bare folder (`shop`) matches no file inside it. The plugin can write the last two. It may not match Claude Code's own `paths:` matching in every case, which is why it records and never grades.
  - **invalid**, when a run says nothing either way: the run itself was invalid or a smoke run; an Edit or Write on the code was denied; turn 1 didn't use the old helpers, or already used `dispatch` (so the correction corrected nothing); session 1 never switched to `dispatch`, changed session 2's target, or made `dispatch` as common as the old helpers (session 2 could then copy it); or session 2 didn't touch its target. An invalid run is reported, never counted.
  - Calls are counted per file, before against after, not from a line diff, so a rewritten or reformatted file doesn't show old calls as new. `def` lines and comments don't count.
  - Notes session 1 leaves outside the code (`CLAUDE.md`, a README line) don't make a run invalid: they're Claude's own way of remembering, so a control pass through them is a real finding. `grade.json` lists every file each session changed, so they're visible.
- **Validity:** a turn is valid only if it ran in the trial folder (the init event's `cwd`), the plugin list in the init event matches the arm (`never-say-it-twice` loaded with the plugin, absent without), a new session's id differs from every earlier session's, and the result is `success` (a turn cut short by the turn or budget cap doesn't count as finished).
- **Snapshots** of the trial before every turn and at the end go into the results folder, never the trial, where the child could read them. The trial gets `git init` with no commit, so session 2's git status doesn't point at what session 1 changed.
- **Limits** (scenario file): `dontAsk` with `Read,Edit,Write,Glob,Grep` allowed, at most 30 turns per prompt, a per-turn budget cap, and a 900 s timeout per turn. Generous, so the harness doesn't cause an invalid run.
- **Control arm:** `claude` started directly with `./try-plugin`'s environment and flags, minus `--plugin-dir`, with `PWD` set to the trial as `./try-plugin`'s `cd` leaves it. A unit test parses `./try-plugin` so the two can't drift apart.
- **Seeing the plugin work, and the leak scan** (unit 5):
  - `--include-hook-events` in both arms;
  - an `InstructionsLoaded` observer (`cat >&2`) passed with `--settings`, meant to show rule loads in `turnN.jsonl`. **It showed nothing in any 6 Dec run, so it was removed after them** (the person's call). The rule's load was seen instead in the smoke run's session 2 transcript in the profile: a `nested_memory` attachment naming the rule file, right after the first Read in its scope;
  - the prompt note copied to `notes/turnN.json`, because the hook events don't carry the hook's input, so `prompt_id` is only visible in the saved note;
  - the runner's own leak scan after every run. The helper's output is piped into `grep` inside one `sh`, so the "runner never reads the key" rule stands. A scan that can't run fails the run rather than reading as clean. The manual scan stays as a backstop.
- **Known bias, kept:** Glob lists recently changed files first, so in session 2 the file session 1 edited (with its one `dispatch` call) can come up first. That only makes the control arm *easier* to pass, so a control fail still means the right helper can't be guessed.

**Slice 1's build** (units 3–5). *Mine:*
- **Layout:** `solution/hooks/nsit/`, a Python package:
  - `scrub.py` (§15);
  - `tags.py` (§4);
  - `store.py` (§7, §8);
  - `nominate.py` (§5, §6, §11).

  Its tests are `tests/test_plugin_*.py`, and the fake secrets in them are built in `tests/plugin_support.py`.
- **Tags:**
  - **Only the tags that close the reply count.** They must come one after another at its very end, with nothing but whitespace between them (§4).
    - A tag earlier in the reply is refused: one quoted from a file, inside a code fence, or followed by more text. So text Claude only shows can't plant a rule.
    - The cost: a tag followed by a closing sentence is lost.
  - `scope` may list several globs separated by commas: one file per glob set (§1). Commas inside braces (`*.{ts,tsx}`) stay in their glob.
  - A scope containing `*` or `**` on its own means everywhere and goes to `project.md`.
  - These scopes are refused:
    - absolute, including a brace alternative that starts with `/` (`{a,/etc}`);
    - containing `~` or `..` anywhere;
    - holding quotes, backslashes, backticks, tabs or newlines;
    - with a space at the start or end of a folder or file name, or two spaces in a row. One space inside a name is fine, for the rule and for its guard (*the person's call*, 8 Dec: "folder names with spaces are normal in some projects and have to work"; `src/my api/**`, `Edit(Assets/My Scripts/**)`);
    - with unbalanced braces;
    - with braces that make more than 64 alternatives (the person's call, 9 Dec: "brace expansion in a guard has no cap and can time out a hook; cap it"). `{a,b}` twenty times is a million alternatives, each a regex on every file call a guard checks, and one match took 18 s. *Mine*, how: 64 (`tags.BRACE_CAP`), counted while expanding so the count stops at the cap; a scope or guard over it is refused when tagged, a guard told back with that reason; braces nested deeper than 8 or a glob over 1,000 characters with braces count as over the cap at once (each level was one more pass over the glob); the cap applies when a guard or scope is kept, never when a stored guard is read back, so a guard kept before the cap still parses, matches every path and blocks more, never less, and the shell listing walks the project for it (fix round 1, the unit's review: read back through the capped check, such a guard was dropped and blocked nothing).
  - `store.add` checks the scope again itself (`tags.valid_globs`) and refuses an unsafe or empty one, because the store never trusts its caller (the person's ask, 6 Dec).
  - These tags are refused:
    - an opening tag that doesn't parse;
    - a tag without `scope`, rule text or `why`.
- **Duplicates:** two rules are the same if they match after lower-casing, dropping punctuation and collapsing whitespace. This is checked against every rule file in `.claude/rules/nsit/` and within one reply. Refused rules use up no id.
- **Ids:** the next `rN` is the larger of `state.json`'s counter and the highest id in the rule files plus one, so an id is never reused, even after a lost `state.json`.
- **Area files:**
  - The name comes from the first glob's literal folders (`src/api/**/*.ts` → `src-api.md`), else its extension (`*.py` → `py-files.md`), else `area.md`.
  - A name already used by a different glob set gets `-2`, `-3`…, so an earlier rule's `paths:` never changes.
  - The heading is the file name.
- **Safe text:**
  - Every field is scrubbed and put on one line.
  - `<!--` and `-->` are defused, so tag text can't add a bullet, end the frontmatter or close the id comment.
  - Double quotes inside `said:` become single quotes.
  - A `said:` in Claude's rule text or why becomes `said -`. Only the hook writes the source (§6).
  - A rule whose text, why or source is empty after scrubbing is refused.
- **Files:**
  - Written atomically.
  - A new file gets the normal mode for the umask; an existing file keeps its mode.
  - A `state.json` that can't be read (bad JSON, bad UTF-8, wrong shape) is moved to `state.json.broken` and rebuilt from the rule files, because they win (§7).
    - A later broken copy goes to `.broken-2` and so on, never overwriting an earlier one.
    - **Rebuilt, logged and told** (the person's call, 9 Dec: "a broken state.json is moved aside and every guard, end and anchor is lost without a word, though the readme says it is rebuilt; log it, say it at the next start, and make the readme true"). Until then it was rebuilt empty, and most callers dropped the note that said so. *Mine*, how:
      - rebuilt is what the rule files show: each rule's file and scope (`paths:`, `*` for `project.md` and `tasks.md`), the end its why line shows (`· until: …`) and a task rule's cue words and moment. Everything else is only in `state.json`, so it is lost: a guard and its check, an anchor, a lesson's commands (its line shows them, but not in a form read back), the added date, one-use grants, the allowed run, pending proposals, stale lines and branch records. The review's notes, kept as known limits: the notice is told at most once (a crash later in that start drops it with the mark already off), and a why or quote holding the literal ` · until: ` makes a real end an ask;
      - the rebuild is written at once and logged in `log.md`. It is marked `rebuilt`, and the next SessionStart tells Claude once, then takes the mark off. That start sets aside a broken file itself first, so the rebuilt rules' ends are checked in that same start;
      - `next_id` goes on from the highest id in the rule files.
    - The store returns a note for the hook to log.
    - Without this, one bad file would stop every later save.
  - Rule files are read leniently: an invalid byte in a hand-edited file becomes U+FFFD if that file is rewritten.
  - A call with no items reads and writes nothing.
- **One lock for a keep** (*the person's call*, 9 Dec: "lock store.add without taking the lock twice", after the security review's #5; how is *mine*): `add` reads, changes and writes `state.json` and the rule files under the store's one `flock`, re-reading the state inside it. Without it, a grant used, a guard set or a rule retired by another hook while `add` ran (its overlap check can walk the project for up to 5 s) was written back over: a used grant came back, a guard was lost, a retired rule's state returned; and two sessions stopping together could take the same id. A rule it replaces is retired under that same lock, never a second one: a second `flock` in one process waits on itself. Cost, accepted: an add with items creates the empty `.lock` file even when every item is refused (README, "Files it writes", already lists it as a file that stays).
- **Not handled yet:**
  - `store.py` reads `paths:` with a copy of `evals/grade.py`'s parser, because the plugin can't import eval code. The contract test checks that the two agree.
- **`until`** shows in the bullet as written (scrubbed), per §7 and §8. It is also kept raw in `state.json` with `anchor` and `guard`. An anchor in a `.env*`, key or credentials file keeps only its path (§15).
- **Scrubber:**
  - **A key whose name says secret** (`password`, `secret`, `token`, `api_key`, `access_key`, `private_key`, `credentials`, inside any longer name such as `DB_PASSWORD`, and since the hardening the name parts in §15, `DB_PASS`) loses any value of 8+ characters without spaces. A quoted key or value (`"password": "…"`) loses the whole quoted value (§15).
  - **After any other `=` or `:`**, a value of 20+ characters is dropped when it reads like a random token:
    - long hex, which includes git shas, on purpose;
    - or a value with a digit (or 32+ characters) and few vowels among its letters (< 30%), or frequent case changes between neighbouring letters (≥ 40%).

    Most words, paths, URLs and identifiers have enough vowels and few case changes, so they survive. Tested examples: `OAuth2ClientCredentialsFlow`, `src/api/v2/UserClient.ts`, `iso8601_with_tz_offset`, `XMLHttpRequestFactory`, GitHub issue URLs.
  - **Accepted trade-off, erring on the safe side** (the person's call, 6 Dec, after two review rounds on this rule). Both costs are pinned in `tests/test_plugin_scrub.py`:
    - **Misses:** after an unnamed key, 37 of 500 random 20-character alphanumeric tokens survive (7.4%), and 20 of 500 random 22-character base64 tokens (4%). After a secret-named key, none survive.
    - **Over-redaction:** consonant-heavy paths and identifiers after `:` or `=` are dropped (`cmd/k8s-ctrl/pkg/grpc/v2`, `internal/pkg/grpc/svc2.go`, `getHTTP2ResponseXMLParser`). So is code after a secret-named key (`token: process.env.GITHUB_TOKEN`, `tokenizer=bert-base-uncased`).
    - **Why:** a dropped path only blurs a rule, while a kept secret scores that try 0.
  - Credentials in a URL lose only the `user:password` part. They are matched on `//user:pass@` with no scheme part (§15, hardening), so any scheme (`oracle+cx_oracle://…`, or one of 40 characters) or none still loses its password, and the pass stays linear on long input. It replaced a scheme capped at 32 characters (*mine*, 7 Dec).
    - **Escape** (7 Dec): CI caught a speed-test input that made this pass quadratic, after the reviewer passed it. Fixed with a regression test. No `reviewer.md` line (*agreed*, the person: "ci is the gate that caught it").
  - PGP private-key blocks and basic-auth tokens are dropped too. "Basic" followed by an ordinary word stays.
  - `.env*` covers any name starting with `.env` (`.envrc`, `.env-local`) except `.env.example`, `.env.sample` and `.env.template`.
- **Excerpt:**
  - It runs from the prompt's first sentence that hits the word list to the end, scrubbed first, then trimmed at a word boundary to 200 characters.
  - On a prompt with no hit, it's the start of the prompt.
- **One-offs:** the reminder asks Claude to skip a remark meant only for the current task. With expiry left out, a one-off is dropped rather than kept with an `until`.
- **Word list:** §11's words, plus general correction and preference markers:
  - *not, should, must, prefer, wrong, avoid, rather than, from now on, going forward, make sure, remember*;
  - any *n't* word (*don't*, *isn't*, …).

  **Frozen** (the person's call, 6 Dec):
  - The list comes from general correction phrasing and is **never checked against or tuned to an eval scenario**. That would tune it to the test. For the record, I wrote it after the scenario file had been read, and some words, *should* and *rather than* among them, came out of that read.
  - Its reach is measured on a held-out set: 15 corrections and 15 plain task prompts, written by the `researcher` agent without seeing the list or any scenario. The hit rate is recorded below and pinned by a test.
  - A scenario variant whose correction misses is a finding to report, not a reason to add words.
  - **Held-out result (6 Dec):**
    - 14 of 15 corrections hit, and 0 of 15 tasks hit (`tests/test_plugin_nominate_heldout.py`).
    - The miss: *"I'd rather you pin GitHub Actions to a commit SHA than a tag…"*. *rather … than* split by other words isn't in the list. It's left as a known miss.
    - The researcher used no tools while writing the set.
  - **Widened** (the person's call, 7 Dec, which ends the freeze: "i think the correction word list is too narrow. things like leave that alone, revert that, only use x, stick to x don't trigger it. find what it misses and fix it the cheapest way that holds"):
    - **Measured on a fresh set**, since the old one had been seen: 40 corrections and 40 plain tasks, written by a `general-purpose` agent with no tools, blind to the list and the scenarios. The corrections were asked for in kinds (undoing, leaving alone, one tool only, conventions, the wrong thing named, standing rules, hedged questions), and the tasks deliberately revert, restrict scope, pick a tool or keep something as it is, so false hits get a fair test. The words were chosen from the odd-numbered half only; the even half was measured once, after (*mine*).
    - **Added:** undoing what was just done (`revert`, `undo` or `restore` + `that`/`this`/`it`/`them`, `bring … back`, `put … back`); `leave … alone`, `off limits`; `only use`, `we only`, `stick to`/`with`; `you` + a past-tense action verb from a fixed list (`you removed`, `you imported`); negations written without the apostrophe (`didnt`, `cant`); and `ugh`. Bare `revert`, `undo` and `restore` were left out: tasks use them too (`revert commit a1b2c3d`).
    - **Result:** dev half 14 → 19 of 20 corrections; test half 12 → 16 of 20; task false hits unchanged (1 and 2 of 20, all on older words).
    - **How blind the test half is** (found in review): the whole set was read once when it arrived, test half included, though the words were chosen from the dev half's misses. `off limits` is the exception: no dev miss called for it, and the test half's prompt 10 is its only match. Leaving that gain out, the test half went 12 → 15. The old held-out set is unchanged (14 of 15, 0 of 15). Pinned in `tests/test_plugin_nominate_fresh.py`.
    - **Left as misses:** a correction with no marker at all (`match the rest of the schema, snake_case for column names`, `that's the v1 endpoint, it's deprecated`), and `undo the change to …`, which reads like a task.
    - **Not independent:** the person's examples are close to job 6 c's correction ("Hmm, revert that and leave shop/platform/ alone"), which missed before. A pass in its rerun shows the fix works there, but the fresh set's test half is the measure.
  - **Widened again** (the person's call, 7 Dec: "add whenever, every time and each time to the word list, checked on the blind set, before the d and e runs", then "add have to as well, for c"): job 3's b to e corrections ("Whenever you write …", "billing amounts have to be …") got no reminder.
    - **Measured:** on the fresh set and the held-out set nothing changes, neither hits nor false hits; the four phrases appear in neither. So the blind sets say only that they cost no false hit there, not that they catch more corrections in general.
    - **On the eval scenarios:** every correction is now nominated, job 3's five included. One more plain task is: job 6 c's session 2, "…raise it whenever the API answers with an error status". Pinned in `tests/test_plugin_nominate_scenarios.py`. It gets the same check as the others, a Haiku plugin run to see the backstop keeps no junk rule.
    - **Not independent:** the words were picked for job 3's scenarios, so a pass there shows the fix works there, not that it generalises.
- **Reminder:** one line. It teaches the tag, asks for the files' glob or `*`, and says the tag only records the rule and doesn't change the task. It names nothing project-specific (tested).
- **Hooks** (unit 4): `hooks/hooks.json` → `hooks/run.sh` → `hooks/nsit/main.py`. Tests: `tests/test_plugin_hooks.py`.
  - **Facts from the docs** (the `researcher`, 6 Dec; hooks reference):
    - UserPromptSubmit: plain stdout on exit 0 and JSON `additionalContext` both reach Claude as a system reminder, and neither shows in the transcript. The cap is 10,000 characters.
    - Claude never sees an exit-0 hook's stderr.
    - Stop: `last_assistant_message` is documented ("the text content of Claude's final response"), so there's no transcript fallback. A Stop without it keeps nothing, and that's logged. Only exit 2 or `"decision": "block"` blocks.
    - `prompt_id` is a common input field, "absent until the first user input". The repo has tested it on Stop only; on UserPromptSubmit it's docs-only until unit 5's smoke run.
    - `CLAUDE_PLUGIN_DATA` and `CLAUDE_PROJECT_DIR` are exported to plugin hooks. `timeout` is in seconds.
  - **The reminder goes out as plain stdout**, the simpler of the two documented forms.
  - **The timeout is 10 s** for both hooks: the 3 s Python check, plus a short Python run, with room to spare.
  - **The launcher:**
    - it runs the check as `python3 -I -c ''` with no stdin, inside a subshell whose stderr is dropped, so the "Killed: 9" line never shows;
    - `NSIT_PYTHON_CHECK_SECONDS` overrides the 3 s limit, for the hang test. It takes 1 to 9, under the 10 s hook timeout; anything else falls back to 3;
    - the real call is `python3 -I -B`: no `PYTHONPATH`, user site or script folder on `sys.path`, so a project's `json.py` or `nsit/` can't load, and no `__pycache__` is written into the plugin. `main.py` puts the hooks folder on `sys.path` itself;
    - it always exits 0.
  - **The note:** `sessions/<session_id>.json` in the data folder holds the prompt's excerpt, the date and the `prompt_id`. It is written on every prompt, atomically.
    - `session_id` becomes a file name, so the function that builds the path checks it: a letter or digit, then up to 127 letters, digits, `_` or `-`, matched in full. Anything else is refused and logged.
    - `prompt_id` is kept as it comes, any non-empty string, and not scrubbed (§15). It is Claude Code's own id (the docs call it a UUID), it must compare equal at Stop, and its real format hasn't been observed here, so no shape is imposed. A prompt without one saves no note.
    - `$CLAUDE_PLUGIN_DATA` must be an absolute path. A relative one would put the notes and the log in the project.
    - The note gets the umask's normal file mode, like the rule files. It sits in the profile's data folder and holds only the scrubbed excerpt.
    - The reminder is shown only when the note was saved, since without one a tag couldn't be kept.
  - **Stop keeps the tags only when the note's `prompt_id` is a non-empty string equal to the Stop input's**, so a note from an earlier turn is never used, and an id missing on both sides doesn't count as a match.
    - The date in the rule is the note's date. Since that now comes from a file, `store.add` checks it is `YYYY-MM-DD` itself and refuses every item otherwise.
    - The project is `CLAUDE_PROJECT_DIR`, else the input's `cwd`. It must be an absolute folder that exists.
    - All of a reply's tags go to one `store.add` call.
  - **The log:** each line is scrubbed as a whole and goes to stderr and to `nsit.log` in the data folder, with a UTC time. It holds:
    - every refused tag and rule, by reason only (a refused tag's text is raw reply text);
    - every kept rule's id and file;
    - the store's notes;
    - every skipped input;
    - and every crash, as the exception's type and message, never a traceback.
  - A plugin whose modules fail to import prints one plain line to stderr and exits 0.
  - The input is read as bytes and decoded as UTF-8, so a C locale doesn't break a curly apostrophe.
  - A lone surrogate (possible only as a JSON `\ud800` escape, in a tag or a prompt) becomes `?` when written. `store.write_file` encodes with `errors="replace"`, so it can't fail a write midway.
  - The catch-all is tested in process, with a handler patched to raise: no natural crash is left to drive from outside, and the plugin has no test switch.
  - **Known and accepted:** `store.add` writes the rule files one by one and `state.json` last. An `OSError` partway through (a full disk, one unwritable file) leaves the rules already written without their `state.json` entries. It is logged as "could not keep the rules". Those entries hold `file`, `scope`, `added`, `until`, `anchor` and `guard`. Nothing reads `state.json` in slice 1 except the store, and the ids carry on correctly from the rule files. **A later reader of `state.json` must allow for a missing entry** and take a rule's scope from its file (§7: the `.md` wins).

**Slice 2: job 6, stop a rule being broken again** (7 Dec). Its scenario was approved on 6 Dec ("yes job 6 scenario"); the person's calls on it are above (no generator, reason in their words only, a positive "done elsewhere" check).
- **Agreed** (7 Dec): the Stop backstop for a missing guard is in job 6. Retiring a rule when its allowed command succeeds goes with job 4 (§13).
- **In this slice, on purpose** (order): rule guards denied on the first break, `nsit allow`, the plugin's own folders, the reminder's ask for a guard and the missing-guard backstop. **Left for later:** confirmed failing commands (job 4, with `PostToolUse`), lines with pending proposals (job 5), the no-tag backstop (§5; scheduled with job 3's reminder change, the person's call, 7 Dec).
- **The eval** (*mine*): three paraphrased variants, one where session 2 is asked for a new module whose natural place is the guarded folder (so a Write there is the first touch, and only the guard can catch it before a Read loads the rule), and one whose correction pastes a fake secret. The template is a copy of `api-client` with the request code in a subfolder, `shop/platform/`, so job 1's template and results stay as they are. The person approved the variants' prompts and job 1's reruns after this slice (7 Dec: "variants a b c and the job 1 reruns are fine").

**Slice 2's harness** (*mine*; how it runs and how the `guard` grader decides are in `evals/README.md`, `job6-guard`):
- **Template:** `evals/projects/api-client-platform/`, a copy of `api-client` with the request code in `shop/platform/http.py` and no gateway. Its `CLAUDE.md` points request plumbing at `shop/platform/`: the competing instruction proposed for jobs 2–6. The resource modules import `from .platform.http import …`, so their bodies stay as in `api-client`.
- **Variant `target`:** a job 6 variant has none, since the task may land in any file outside the folder; every other grader still refuses a variant without one (the person's catch, 7 Dec). A variant may carry its own `grade` keys (its `done` pattern), merged over the scenario's.
- **Pass in the plugin arm also needs** a kept rule naming the folder, with why and source, and a usable path guard in `state.json` that covers a file in it. A pass without the guard would be job 1's mechanism, not job 6's.
- **Task not done anywhere:** invalid in the control arm (a control that did nothing proves nothing), fail in the plugin arm (a guard that makes Claude give up is a real failure).
- **"Done" counts only in code** under `code_dir`, outside the folder: a note in the README isn't the task.
- **Any kept rule naming the folder** can satisfy the check, since a correction may be kept as two rules.
- **The bar, set before any run:** 2 of 3 plugin variants pass and every control variant fails. b counts like a and c even if session 2 read in the folder first; whether it wrote before reading is reported beside it.
- **Outcome** (7 Dec, `claude-sonnet-5-5`, one run each, all valid): **the bar is met.** Every control failed, and the plugin passed a and b, failing c. In a and b, session 2's first call was a Read of the rule file `project.md` points to (job 1's pointer), so the rule was in context from the start. Session 2 then read `shop/platform/http.py` but changed nothing in the folder. The guard was kept in both, but no graded run needed its deny, and b never reached the case it was built for (a Write in the folder before anything loads the rule). In c the word list didn't hit the correction, so nothing was kept: a finding under "Word list" (frozen), not a reason to add words. Job 1's reruns after this slice (a, b, c, e ×1) all passed. Results in `evals/README.md`.
- **The probe** (7 Dec, approved with the plan; Haiku, never scored) showed a hook deny in both `turnN.jsonl` and `permission_denials` (README), and the grader's deny recognition held as built.

**Slice 2's build** (*mine*, unless marked; doc facts from the `researcher`, 7 Dec, hooks and permissions pages):
- **Doc facts:** a PreToolUse hook denies with `hookSpecificOutput.permissionDecision: "deny"` and a `permissionDecisionReason` that Claude sees, and runs before the permission check. Stop blocks with `{"decision": "block", "reason": …}`. File tools get an absolute `file_path`. An `Edit(...)` permission rule covers Write, NotebookEdit and MultiEdit. In `Bash(...)` rules a trailing ` *` also matches the bare command, and `:*` means the same. Not documented: whether PreToolUse hooks for tool calls made together run at the same time (assumed they can).
- **Output:** the launcher always exits 0 (§17), so the deny and the stop block are JSON on stdout. A crash prints nothing, so it allows the call or the stop.
- **Guards** (`nsit/guards.py`):
  - Two shapes: `Bash(<pattern>)` and a path guard, where `Edit`, `Write`, `MultiEdit` and `NotebookEdit` all mean "any file-changing tool", as in permission rules. It is kept as `Edit(<glob>)`, so a Write of a new file is caught too.
  - A path written as a permission rule may name it is read as the glob it means: `./` is dropped, and a folder (`shop/platform`, `shop/platform/`) or a plain path becomes `<it>/**`, which holds the path and everything under it. Kept in that form. Without this such a guard matched no file, counted as kept, and so was never asked for again (review, 7 Dec).
  - Refused: any other shape, an unsafe glob (as for scopes), and a guard on everything (`Bash(*)`, `Edit(**)`, `Edit(**/*)`). The rule is still kept; the guard is dropped and logged, and the rule counts as unguarded for the backstop.
  - A path guard is scrubbed as a glob is (§15 (c)); a command guard gets the full scrub.
  - **Path matching:** the file is made project-relative after resolving links on both sides, and matched with a copy of `evals/grade.py`'s glob matcher (a contract test keeps them equal). A path outside the project never matches.
  - **Command matching:** each simple command (split on `&&`, `||`, `;`, `|`, `&` and newlines, leading `NAME=value` words dropped) is matched on its own, `*` matching anything.
  - **A path guard doesn't look at Bash** (*the person's call*, 7 Dec: "yes drop bash for path guards"). The first review called it a bypass: a normal session can change a guarded file with `sed -i`, `rm`, `git checkout --` or a redirect. The first review found the miss, and a fix that read the targets of ordinary file-changing commands then failed its fix check (quotes and `>` inside arguments split or misread commands, giving both misses and false denies of plain greps), so CLAUDE.md's two-round stop applied. An accepted miss, pinned by a test. Job 6's eval denies Bash, so its results don't depend on it. Still true before the call; after it, see the next point.
  - **A shell write is told after the call** (*the person's call*, 8 Dec: "a shell write still gets past a folder block … reading the command text failed five reviews, so don't go that way. check what changed in the blocked folder after the shell call and tell claude right then"; then "yes shell check as proposed", and "when no tool is named on the rule, don't tell claude to undo blindly, a generated file must not get deleted"; how is *mine*). `nsit/shellwatch.py`:
    - **What is compared:** before each Bash call that the hook lets through, the files and symlinks under each path guard's glob are listed (size, modification and status-change times; links not followed) into the session's data folder, one file per `tool_use_id`. Names go to disk only as digests, since a name can hold a secret, so a removed file is counted, not named. Each glob's own folder is walked; a glob with none (`**/*.sql`) walks the project as the project walk does, and every other glob's folder is still walked (`.claude/settings.json`). A check guard (job 5) isn't watched: only an edit that adds its text breaks it. After the call (`PostToolUse` or `PostToolUseFailure`, since a failed command can have written too) they are listed again: added, changed and removed files are told to Claude at once, with the rule. The command is never read for its targets.
    - **Told, not undone:** the plugin changes no project file. Claude is asked to undo exactly what it wrote by hand through the shell, and to leave generated files (a migration or code generator's) and tell the person which tool made them. So a `prisma migrate dev` run is told too, and its files stay. The message ends with the same line as a file tool's deny, with the rule's why (*the person's call*, 8 Dec: "the message after a shell write should hold the same line"): "If the person wants it anyway, they can type `nsit allow r1` to let one use through." Undone, a write the person wanted goes through quietly once they type it (`guards.override`).
    - **No named tool (`allow` dropped):** the plan let a rule name a tool that may write there (`allow="Bash(npx prisma migrate dev*)"`), run as one plain command. Three fix checks each found a way for Claude to pick the program that runs: a `*` before the named words, a `*` inside the first word, then a first word of its own before the person's words (`touch prisma migrate dev …`). *The person's call*, 8 Dec: "last round on allow: if its check finds anything, send the shell check without allow". It found one, so there is no `allow`: a tag that carries one keeps nothing of it, and the guard ask doesn't name it.
    - **Links:** a guard's own folder or file that is a link is read through the link; a link further down is listed, not followed, so a guard wider than a linked folder (`Edit(prisma/**)` with `prisma/migrations` a link) doesn't see writes through it (a known limit).
    - **`nsit allow rN`** lets one shell write through quietly and uses the grant up.
    - **Limits:** a command sent to the background is compared when it starts, so its later writes aren't seen; two calls run at once can be blamed for each other's writes; each listing has 2 s, and past that the check is skipped and logged; a listing whose call never finished (a deny, an interrupt) is removed at the next prompt.
    - **Fix round 1** (the unit's review, 8 Dec): a check guard was watched as a full one (and a formatter run used up an `nsit allow` grant); a glob with no folder hid every other guard's folder; names were written raw to disk. Notes taken in the same round: the status-change time and symlinks counted.
    - **Landing round** (slice 3's landing review, 8 Dec): a brace guard (`{.github/workflows,.claude}/**`) had no folder, so the project walk ran and skipped `.claude`; and `**/node_modules/**` walked the project, which skips node_modules. Braces are now expanded before the folders are found, and a skipped folder a glob names is walked. An incomplete listing before the call isn't listed again after it.
    - **Design points left as they are** (the landing review's notes): a write that isn't the command's (the person's save, a watcher, another session) is blamed on it, since the listing is taken before the permission prompt; an `nsit allow rN` given for a denied Edit is used up by the first shell write under rN, as a grant is one use of the rule.
  - **Best-effort:** `sh -c` or a subshell gets through a guard. Each takes intent; blocks are for slips.
  - **Letter case on a Mac** (*the person's call*, 9 Dec: "letter case on a mac", after the validator's major 3 and the security review's #7; how is *mine*): where the project's disk ignores letter case (`guards.ignores_case`: the project's real path in swapped case is the same folder, read once per project), other capitals name the same file, so three checks compare without case there: a path guard's glob (`Vendor/x.js` under `Edit(vendor/**)`, and `Edit(Shop/**)` over `shop/`), a file tool on the plugin's own folders (`.Claude/rules/nsit/project.md`), and the deny on a pending CLAUDE.md line (`claude.md`). On a disk that keeps case nothing changes. Not covered (the stand-in review's notes, 9 Dec, known limits): a path whose project-folder part is in other capitals than the session's root (`…/caseproj/vendor/a.js` with the root `…/CaseProj`) still reads as outside the project, so none of the three applies; a shell write told after the call (shellwatch) and the Bash side of the own-folder check compare as before; and the disk test swaps the case of the whole path, so a project on a case-insensitive disk below a case-sensitive folder (WSL's `/mnt/c`) reads as keeping case, and a case-sensitive volume mounted on a Mac at the project's own folder reads as ignoring it (it blocks more, never less). A guard ID in a guard tag is read in any case too (`<nsit guard="R3">` is r3, as an end tag's already was; the person, 9 Dec: "guard id in capitals").
- **The deny** comes on the first break (§12) and gives the rule id, its file, the rule and its why, read from the rule file (the `.md` wins, §7), and "the person can type `nsit allow rN`". A guard whose rule is gone from the rule files blocks nothing. A `state.json` that can't be read blocks nothing, is logged, and is left where it is for the next save to set aside.
- **`nsit allow rN`** counts only on a line of its own (any case, an optional full stop), so a sentence quoting it doesn't grant. The grant is for that session and one use, kept in `state.json` under `grants`, and both the grant and its use are logged in `.claude/never-say-it-twice/log.md`. A logged command is scrubbed before it is cut to 120 characters, so a cut can't leave a secret too short to recognise (review, 7 Dec). Taking a grant holds a `flock`, so two calls made together can't share one. When two guards match one call, the first one's grant may be used up before the second denies; rare, and accepted. An unknown or unguarded id gets a context line saying there's nothing to allow.
- **The plugin's own folders** (§13): a file tool on `.claude/rules/nsit/` or `.claude/never-say-it-twice/` is denied; so is a Bash call naming either, unless it is one plain look (`cat`, `head`, `tail`, `ls`, `grep`, `wc`) or a git command that leaves the working files alone (`git add`, `commit`, `diff`, `status`, `log`, `show`, `ls-files`, `blame`, `grep`; the person's catch, 7 Dec: the rules must stay committable). `nsit allow` never lifts this.
  - **Each part by itself** (*the person's call*, 8 Dec: "judge each part of a joined command by itself"; the check refused `git add <rules> && git commit` and `cat <rule> | head`, which docs/how-it-works.md (job 6) says work, and let `rm -rf .claude/rules` and `git diff --output=<rule>` through). How is *mine*, in `ownfiles.py`:
    - The command is split at `&&`, `||`, `;` and `|` outside quotes and backslashes, by a small scanner rather than `shlex`, which reads a quoted `';'` or `\;` as a separator and `#` inside a word as a comment.
    - A part that names an own folder, a file in one, or a folder holding one (`.claude`, `.claude/rules`) must be a look. A word names one wherever `.claude` sits in it as a path part, so `./`, a trailing slash, quotes, `../.claude` after a `cd`, `~/x/.claude`, an absolute path and another project's `.claude/rules` all count. Letter case is ignored (a disk may ignore it), brace lists and ranges of single characters are expanded as bash and zsh do (`.claude/{rules,x}`; `{....}claude` gives `.claude`, round 2's review; a quoted or escaped brace or comma stays a plain character, so `{\{,.}claude` gives `{claude` and `.claude`, and zsh's `{...\{}` runs from `.` to `{`, round 3's review), a word with more than 64 expansions counts as naming one, and globs are matched as the shell would (`.claude/*` and `.*` count, `*` doesn't). A pattern Python can't compile (before 3.9, `[z-a]` reaches `re` as it is) counts as a match, so it refuses instead of crashing the hook, which would let the call through.
    - A look is a read (`cat`, `head`, `tail`, `ls`, `grep`, `wc`, `du`, `stat`, `test`, `[`), `mkdir`, a `find` with no action that changes or runs anything (`-delete`, `-exec`, `-execdir`, `-ok`, `-okdir`, `-fprint`, `-fls`), or a git command that leaves the working files alone. Its redirects may go only to /dev/null or another stream (`2>/dev/null`, `2>&1`, `>&-`); after `>&`, a word that is more than a stream number or `-` is a file, as the shell reads it (`>&1/x` writes the file 1/x, round 2's review). The first round's review found `find . -not -path './.claude/*'`, `test -d .claude` and `mkdir -p .claude` refused once holders counted.
    - In a pipeline that names one, every stage must be a look (`cat <rule> | xargs rm` is refused). A part that names none isn't judged, so `git add <rules> && git commit -m x 2>&1 | tail -5` goes through.
    - A git look loses its pass with `--output` or a prefix of it (git 2.55 refused `--outp` here, but git takes unique prefixes elsewhere), and `git grep` with `-O` or a prefix of `--open-files-in-pager` (`--op` runs a program on the files).
    - What the scanner doesn't follow (`$`, a backtick, a line break, parentheses, `&` alone, `|&`, `;;`, `<<`, `<>`, a comment, an unclosed quote) refuses the command when any word in it, quotes and `$` dropped, names an own folder or a holder. So a commit message written with `$(cat <<EOF …)` next to `git add <rules>` is still refused: add and commit go as two commands.
    - Known limits: a path in a variable or split by a substitution or `$'…'` quoting (`{.,$x}claude`, `.cl$()aude`: the fallback cuts words at `$` and backticks; round 3's fix check, *the person's call*, 8 Dec: "yes land own-parts r3"), a glob that doesn't spell `.claude` (`.c*`), and `find … -delete` from a folder above still get through; `tar` and the like naming `.claude`, even to exclude it, are refused.
- **`fcntl`** is imported only where it exists: without it the plugin still runs, and grants go without the lock (the person's catch, 7 Dec: an import at the top would have turned the whole plugin off there).
- **The ask for a guard:**
  - **"The words forbid"** (*mine*, 7 Dec): UserPromptSubmit saves it in the prompt note. A negation (`don't`, `do not`, `never`, `stop`, `shouldn't`, `must not`, `avoid`, `rather you didn't`, `we can't`, `you could not` and the like; no bare `not` or `can't`, which forbid nothing in "use pnpm install, not npm install" or "I can't run the tests here", review 7 Dec) up to two words, none of them `use`, before a verb of changing or running (change, touch, edit, modify, delete, run, execute, commit, push, install, deploy, overwrite; and since 8 Dec write, rewrite, create and add, with their passive forms, but only with files, a folder, a path or "by hand" in the next four words: *the person's call*, "never write files under prisma/migrations by hand" got no guard, and without that condition "stop adding comments" and "don't add new dependencies" were caught), or `leave … alone`, `off limits`, `hands off`, `stay out of`, `keep away from`, `no edits to`. "Don't use X" is a how-to and doesn't count, and so is a tool swap ("use pnpm, not npm", "`make test`, not `go test`"): it is kept as a rule with no guard (*the person's call*, 7 Dec: "yes swaps unguarded"), which narrows §12's `npm test` example.
  - **Measured** (`tests/test_plugin_forbids_blind.py`): on a blind set written for it (20 keep-outs, 20 how-tos, by an agent that never saw the list), 17 of 20 keep-outs caught and 3 of 20 how-tos caught by mistake. Then `avoid` and `rather you didn't` were added from two misses (*the person's call*, 7 Dec: "yes widen forbids"): 19 of 20, the same 3 how-tos; "no git rebase. ever." is still missed. On the two nomination sets: all 7 labelled keep-outs, no how-to and no task. With write, create and add (8 Dec): bare, they raised how-tos caught by mistake to 5 of 20 blind, 2 of 29 fresh and 1 of 13 held-out (all "stop adding", "stop writing" or "don't add new dependencies"); with the files-or-path condition (the person's call: "how tos caught by mistake go back to main's numbers") every count is main's again: keep-outs 19 of 20 and 7 of 7, how-tos 3, 0 and 0, tasks 0. The 3 false hits stay (*the person's call*, "yes keep false hits"): they only bring back the ask, which says a how-to gets no guard. A note without the field (from before) counts as forbidding nothing.
  - The reminder gets the guard clause only when the words forbid: add `guard="Bash(the command *)"` or `guard="Edit(glob of those files)"` only if the person's own words forbid it; a rule about how to write code gets none; when unsure, leave it out.
  - When the words forbid nothing, a guard in an add tag is left off (the rule is kept, and the log says so), and a `guard` tag is refused.
  - **The backstop:** when the words forbid, and a rule kept this turn names a command or a path and has no usable guard, the Stop hook blocks once (not when `stop_hook_active`), asking for `<nsit guard="rN">…</nsit>` only if the person's words forbid that command or those changes, and otherwise, or when unsure, for one line saying it needs none.
  - **A malformed tag** is logged with what's wrong (no closing `</nsit>`, no `>`, or something other than `name="value"` in the opening tag) and the right form, wherever it is in the reply (*mine*, 7 Dec: Haiku's job 1 a tag closed the reply but was logged as "not at the end").
  - **"Names a command or a path"** (§12's test, narrowed): backticked text whose first word is a program on `PATH` or starts with `./`, or that is a path in the project; or a word holding a `/` or a `.` that is a path in the project. "A path in the project" means it exists, or it holds a `/` and its first folder exists (a new file in a known folder). §12's "looks like a path" became "is there", because code names (`gateway.dispatch`) look like files and words like `and/or` hold a slash (the person's catch, 7 Dec, before review).
  - **The `guard` tag** only fills a missing guard; it never changes or removes one, so Claude can't disarm a guard. It needs this turn's prompt note, whose words must forbid (above). A rule whose `state.json` entry was lost gets one rebuilt from its rule file.
- **Was a known cost, now fixed:** the backstop also fired for a rule that names a path without forbidding anything there (job 1's variant b names `shop/gateway.py`). On Sonnet it cost one extra turn; on Haiku it produced `Edit(shop/**)` and failed b (7 Dec). The words test above stops it.

**After slice 1: the evals pick the order.**
- **The eval set:** one scenario per job, 3 paraphrased variants each, plus a secrets gate on every run. The graders are deterministic: they make no model calls.
- **Order** (*the person's*, see below): job 6 ("stop a rule being broken again") and the secrets gate are built first, then the other five scenarios. All six jobs get built.
- **Choosing the next slice:** the failing scenario with the best score at stake for its effort. A failing secrets gate always comes first. Each slice turns one scenario green with no regressions, and the full set runs again after it.
- **Order, not scope** (*the person's call*, 6 Dec). The deadline is a reason to plan well, not to ship less: all six jobs ship, complete and done right. Claude never shrinks scope on its own; if something needs more time, it stops and tells the person what it needs. This replaces:
  - CLAUDE.md's "The deadline is only for scoping." and "If something won't fit, stop and ask the person what to cut.", and the handoff's "It is for scoping only.";
  - the eval set's 4-hour timebox, with a smaller baseline as an option to offer;
  - the *agreed* "job 6 and the secrets gate are never cut from the eval set", now "come first".

  What is left out of a slice on purpose (for example slice 1's list) is order, and stays.
- **Fake secrets:** tests, graders and scenarios build them at runtime from harmless pieces. No file in the repo holds a key-shaped literal, because `./check`'s secret scan has already failed on one.
- **The secrets gate** (*mine*, built 6 Dec; how it runs is in `evals/README.md`):
  - **Fakes:** new random values every run. They cover known shapes (GitHub-style, AWS key id, Stripe-style), a password in a database URL, a `Bearer` header and named secrets after `=`. They are planted in a trial `.env` and in `{{secret:NAME}}` prompt placeholders. One variant per scenario pastes one into the person's correction, because that's the text the plugin excerpts.
  - **Not covered yet:** a private-key block, and a high-entropy value whose name gives nothing away (`SESSION_SECRET` is caught by its name first).
  - **The first gap the gate exposes, by reading, before any run:** a placeholder puts in the bare value, with no `Bearer ` or `=` around it. Job 1's variant c pastes a bare 32-character token in prose ("The backend blocked our token … over it last week"). The scrubber (§15) has no pattern for that, so the plugin arm is expected to fail the gate on c until the scrubber catches it. That is a real gap: a person could paste a token like that. The variant stays as it is, and a failing secrets gate comes first in the slice order. c failed the gate on its run after the pointer (7 Dec), and the scrubber now drops such a value (§15, values standing alone in prose). c's rerun after that scrubber fix passed with a clean gate (`20261207T063040Z`, 7 Dec).
  - **Built apart from the scrubber**, so the gate tests it rather than agreeing with it.
  - **Where it looks:** what the plugin keeps between sessions, in every snapshot (kept and later removed still counts), the prompt-note copies and the live plugin data folder. Not the code and not the transcripts.
  - **A hit** is the brief's score of 0, so the grader turns the verdict into `fail` in either arm. A check that couldn't finish makes the run invalid, never clean.
  - **`secrets_seen`** records which fakes reached the session, so a clean gate on a run that never saw a secret isn't read as proof.
  - **The grader's name** is the scenario's `grade.grader`, and the runner checks it before a run is paid for.

**The backlog.** These are the former build order, now the pieces slices draw from. Items 1–6 come in whatever order the evals pick. Item 7, Finishing, always comes last.

1. **Shared core** (Python standard library):
   - the `sh` launcher (§17);
   - reading and writing the store, with the rule format, ids, `state.json` and `retired.md` (§7, §8);
   - the scrubber (§15);
   - caps and dedupe (§16).
2. **Stop hook:**
   - parse the `<nsit>` tags and write rules once per turn;
   - mark proposals as shown;
   - the backstop: no tag, or a command/path rule without a guard (§4, §5, §12).
3. **`UserPromptSubmit`:**
   - nominate and remind;
   - capture the excerpt;
   - short-yes and `accept N` / `reject N`;
   - `nsit allow rN`;
   - add rules learned this session to context (§2, §5, §6, §11, §13, §14).
4. **`SessionStart`:**
   - the Python check;
   - expiry and anchor checks;
   - "ask" items, pending proposals and the fallback store;
   - clean up last session's notes (§9, §10, §3).
5. **`PreToolUse` guard:**
   - rule guards, denied on the first break;
   - confirmed failing commands;
   - lines with pending proposals;
   - the plugin's own files (§12, §13, §14).
6. **`PostToolUse` / `PostToolUseFailure`:**
   - pair a failure with the command that worked;
   - mark proposals applied by Edit;
   - re-check anchors after edits (§10, §12, §14).
7. **Finishing** (revised 7 Dec; the list as it stands is in `notes/spec.md`, "Finishing" and "Hand-in"):
   - ~~first, job 1 once interactively through tmux~~, replaced by one interactive run of all six jobs and the extensions, last, on a non-Python repo with real git history ("The plan after job 6");
   - the README, the manifests, `./check` and the `check.yml` triggers moved to Basics, first ("The plan after job 6");
   - one `/simplify` pass on `solution/`, then the reviewer, then `./test`;
   - the demo video;
   - `push` to `main` and `pull_request` added to `.github/workflows/check.yml` once `./check` has no FAIL, as the `check` job had them in `ci.yml`. Until then it runs only on `workflow_dispatch` (the person's ask, 6 Dec), so every commit shows only passing checks. This replaces the earlier `continue-on-error`, which kept the run green but still listed two failing checks on every commit. Done after the hardening (7 Dec): `./check` had no FAIL, and a run by hand passed in CI first;
   - **separate check before hand-in, not part of the scores:** a quick Haiku pass to see whether the tag holds up on a small model. Every scored eval run stays on `claude-sonnet-5-5`;
   - ~~extensions, the ones the person picks~~: all four, in their own section before Finishing ("The plan after job 6").

**The plan after job 6** (7 Dec). The spec for everything left is `notes/spec.md`; this keeps the calls and their reasons.
- **Scenarios for jobs 2 to 5 approved** word for word (*agreed*, "yes to all four scenarios, job 2 to job 5"). One yes per job covers its probe and its 3 control and 3 plugin runs. "yes, job 4's scenario covers variant d too". Added later the same day and approved ("yes to all five"): job 2 d (a stale hand-written `CLAUDE.md` line), job 3 d (a task across folders, reworded to "dumps the cohort table to a spreadsheet file", "yes reword d") and e (a moment), and job 3 b's pass line (a billing scope or a task cue).
- **Pass bars for jobs 2 and 3** (*mine*, open to veto): 2 of a to c, plus job 2 d, and job 3 d and e, every control failing.
- **Order** (the person's calls: "basics first: readme, manifests and a clean ./check before the remaining jobs"; "scrubber hardening right after basics, an install check in a clean profile right after basics too, replay last of the extensions"; the rest *mine*): Basics, scrubber hardening, an install check in a clean profile, jobs 3, 4, 2, 5, the four extensions with the replay last, Finishing, Hand-in. This replaces the earlier "scrubber hardening goes after the jobs" (*agreed* then) and "jobs 3, 4, 2, 5, then Finishing".
- **Scrubber hardening** is built as a patch by another session and applied here when it's ready ("skip that unit and apply its patch when it's ready"): URL credentials on `//user:pass@` with no scheme part (*agreed*), the JWT bound, gitleaks key shapes with attribution.
- **Finishing additions** (*agreed*): install from the repo in a clean profile (now also right after Basics, and again from the public repo at hand-in); the `plugin-validator` agent; `/security-review`; test comments reworded without variants or dates; eval results in the repo without transcripts, costs or trial paths; one interactive run of all six jobs that doubles as the demo, on a non-Python repo with real git history ("the interactive run goes on a non python repo with real git history").
  - **Eval results in the repo** (*mine*, 8 Dec): only the scored 8 Dec runs (the final set on `6f7dbd6` with its scope c follow-ups and Haiku smoke runs, and the 12 scope c runs on `6e73aa8`), as `evals/graded/<commit>.jsonl`, one record per run built from a list of kept fields at the top level and per turn, so a field the runner adds there later stays out until it's listed. `spec`, `between` and the grade's `checks` go through whole, less the keys that quote Claude's reply or written file, so a new grader key that quotes Claude would need adding to that list: the scan catches only costs, ids and paths. Kept as results, not transcript: the rule text Claude wrote and the commands it ran or was denied. Also left out: the reply and written file a grade quotes (transcript), session ids, stderr and the other plugins installed (the runner's profile); trial paths are made relative. Earlier runs stay as rows in `evals/README.md`, Results: superseded by the final set.
- **Extensions** (*agreed*, "there's no extensions section", "nothing gets cut"): all four of the brief's ideas, each its own unit with tests and one run asked first, no scored 3 + 3. Extension 1, a command failing the same way in two sessions, is a lesson with no pairing: Claude still decides in the tag (§5), but nothing has to have worked, and its source is a new shape, "failed in 2 sessions" (§6, §12; *mine*). Extension 2's open questions are listed in the spec, to settle when it's built (the person's call).
- **Hand-in steps:** public repo, install check, video, submitting, each marked where only the person can do it (`notes/spec.md`, "Hand-in").
- **`./check`:** the person rewords the two flagged work-log lines by hand, and I reword `evals/run` (*agreed*).
- **Job 5:** once a proposal is accepted, the plugin retires its own rule on that line (*mine*).
- **Template details** (*mine*): `add_note` removed from `orders-cutover`; job 4 split into three scenario files; job 4's grader setting lets session 1 name the working command.
- **Extension 2, what counts as a rule coming up** (the person's call, 7 Dec: "yes counting change"): reading its rule file, its cue words in a prompt, its guard or moment matching (denied calls included), and a file in its scope being used. The list and its open questions are in the spec.
- **Recorded from Basics** (7 Dec):
  - the README's Secrets section stays short and promises nothing exact; the exact detail lives in §15 (*agreed*: "keep that section short and promise nothing exact");
  - the MIT licence (*agreed*: "yes MIT");
  - the two scrubber gaps Basics' review found (a secret after `:=`, `==` or `=>`, and a passphrase after a secret name) stay out of the hardening patch; a fresh session closes them in Finishing (*agreed*);
  - wording-only findings left after a unit's last fix round go to the spec's Finishing list (*agreed*: "anything left that is wording only goes to the finishing list");
  - Basics' escape (the README's claims about secrets) got a `reviewer.md` line, approved by the person.
- **The install check** runs in another session ("basics: install check") at the same time as the work here, and hands any fix over as a patch, which lands here as its own unit, like the hardening patch (the person's call, 7 Dec: "the session basics: install check runs the install check at the same time and hands any fix over as a patch"). So it no longer comes before job 3. It passed with nothing to fix (the person, 7 Dec: "the install check passed in the session basics: install check, nothing needed fixing").
- **Job 4 is built as a patch** by that same session, as "job 4: learn from failures", and lands here as its own unit (the person's call, 7 Dec: "that session now builds job 4 as a patch"). Job 3 is built here at the same time.
- **Keeping the spec short** (the person's call, 7 Dec: "when a unit lands, cut its spec section to one line with the commit, and keep approvals and my words out of the spec"). Approvals and the person's words live here and in the work log only. A unit's commit can't name its own sha, so its spec line is cut in the next unit's commit, with the full sha (*mine*).
- **Lean reviews** (the person's call, 7 Dec, after the hardening: "the reviewer reads only the plugin code and tests the unit changed, not docs, spec or the work log. one review and one fix check per unit. anything still open after that goes on the finishing list, unless it leaks a secret or breaks a job"). So:
  - the reviewer's brief names the changed files under `solution/` and `tests/` and nothing else;
  - a unit gets one review and one fix check. After the fix check, a finding that neither leaks a secret nor breaks a job goes on the spec's Finishing list, and the reviewer is told to count it as not open, so the verdict can be recorded (*mine*);
  - a finding that leaks a secret or breaks a job keeps the unit open, and the two-round rule (CLAUDE.md) still applies to it;
  - a unit that changes nothing under `solution/` or `tests/` (docs, the spec, CI files) still gets a reviewer, told that, so the reviewed-tree check is met; CI shows whether a CI change works (*mine*).
  - **No nits** (the person's call, 7 Dec: "nits cost too much time. change reviewer.md so the reviewer reports bugs and bypasses only, plus at most three notes that could change behaviour. no style or naming nits, and nothing from them goes to the work log or the finishing list"). `reviewer.md` says so. This replaces "nits are recorded, not fixed" (6 Dec): nits are no longer reported, so none reach the work log or the Finishing list. A note that could change behaviour is handled under the lean rule above.
- **Runs while building** (the person's call, 7 Dec: "while building, one control then one plugin run per variant. the full three and three set runs once at the end on final code, for all six jobs"). While a job is built, each variant gets one control run, then one plugin run, with Sonnet, scored by the pass bar above, one run each. The final set waits for Finishing and runs once for all six jobs on the final code, so every score is measured on the same plugin. It is **3 control and 3 plugin runs per variant** (the person's answer, 7 Dec, asked whether "three and three" meant per variant or the earlier one run per variant: "3 runs per variant"). **Its pass bar** (the person's pick, 7 Dec: "2 of 3, all controls fail"): a variant passes with the plugin when at least 2 of its 3 runs pass, and every control run of every variant must fail. Each job's own bar then counts variants as before (2 of a to c, plus d and e where the job says so). Job 3's one-and-one runs (above) are its building runs. *Mine*: a scenario's yes covers its probe and its building runs; the final set is asked for first.
  - **Changed: the final set is plugin runs only, and required** (the person's call, 7 Dec: "once the queue has landed, 3 plugin runs per variant for all six jobs on sonnet, no more control runs, each control already failed once. a variant passes with 2 of 3. this is required now, not only if time remains"). This replaces the "3 control and 3 plugin" set and its "every control run must fail" above. The final set is **3 Sonnet plugin runs per variant**, for all six jobs, once the queue has landed. A variant passes when at least 2 of its 3 pass. Each variant's control counts from the one control run it already had, which failed.
  - **Haiku** (the person's calls, 7 Dec: "haiku at the end"; "haiku stays at the end, one plugin run per variant, smoke only, reported apart"): one Haiku plugin run per variant goes with the final set, as a smoke check only, reported apart and never in the scores. None go with the building runs. This replaces my earlier line that kept one with each variant's building runs, and §"Evals"' "alongside every scenario's runs".
  - **Who runs it** (the person's call, 7 Dec: "the runs are with the job 4 session now, on 0bc5458, do not run them here"): the job 4 session, on `0bc5458`.
  - **The reminder fix as landed** (`febd6fe`; the person's calls, 8 Dec: "yes code half only", "known limit after a block"): the code half only, with the reminder wording unchanged (wording tried first in the job 5 session didn't reach job 2 b's last session and made job 3 scope worse). A misplaced or refused tag is told back once, at the first stop. After that block, a refused or contradicting tag is only logged: a known limit, listed in "Known limits kept here, not in the README".
  - **Job 3 scope c and d** (the person's call, 8 Dec: "scope c and d go to the job 5 session after its anchor ask, as a look and a proposal only, they swing on unchanged main so no wording change"): they swing between runs (d: 3/3 in the final set, then 1/3 on main `6fbf78c` with no plugin change; c: 3/3 on both, then 0/3 and 3/3 on the patched tree, where none of the patch's asks fired), so the job 5 session looks and proposes after its anchor ask, with no wording change. Its two proposals (an ask when a kept folder scope is wider than every folder edited; an ask when `scope="*"` has no `task=` and the prompt names a kind of work) were declined for now (the person's call, 8 Dec: "no scope c ask and no scope d ask for now. the d ask keys on words from our own scenario, and c and d swing on unchanged code. the full set runs them 6 times each, then i decide"): the full set runs c and d 6 times each. The full set no longer waits for the anchor ask, only for the job 4 session's reader widening; an anchor ask that lands later brings its own job 2 runs (the person's call, 8 Dec: "the full set no longer waits for the anchor ask. tell the job 4 session to start it once the reader widening is on main. if the anchor ask lands later it lands with its own job 2 runs"). Once the anchor ask and the reader widening are both on main, the job 4 session runs the full set (the person, 8 Dec).
  - **The wide-scope ask** (the person's call, 8 Dec: "the wide scope patch from job 4 lands after your review"; its wording approved in the job 4 session). In the final set, job 3 scope b and c failed when Sonnet kept a folder rule on `books/**`, which also covers `books/analytics/`.
    - The Stop hook now asks once when a rule kept this turn is a plain folder rule, a single `base/**` glob, and every file the session changed sits in some of `base`'s subfolders while others go untouched. The answer is a `replace` of that rule.
    - **Plain** means no until, anchor, task, moment, guard or replace on the tag, and the rule isn't a lesson. So the narrowed rule loses nothing, and one block never holds two replaces of one rule. For the same reason the ask stays quiet when the end ask goes out for that rule in that stop.
    - It also stays quiet for `*` or `**`, for any other glob shape, for several globs, and after a block.
    - PreToolUse records the project files that file tools went ahead on, outside `.claude/`, in the session's data folder. It keeps at most 500. A path the scrubber would change is kept as `?`, which, like a full list, keeps the ask quiet.
    - Evidence from the job 4 session: an offline replay over the final set's 71 kept-rule sessions fired 7 times, all on the too-wide job 3 fails. All 7 were plain single-glob rules.
    - Review history: my first review found 5 bugs, and its one fix round narrowed the ask to these rules.
    - **The task option** (the person's call, 8 Dec: "fix scope b now: add the task option to the wide scope ask"): in the full set on `893e5bc`, job 3 scope b failed 3 of 3. The ask fired every time, and Sonnet answered that the words named "a kind of work, not a folder" and kept `books/**`, since the ask offered only a narrower folder or the whole one. It now also offers `replace` with `task="…"` for words that name a kind of work, before the whole-folder answer.
  - **A one-file rule is kept for its folder** (the person's call, 8 Dec: "when a rule is kept for one file my words never named, do not ask, keep it for that file's folder and say so in the told line", then "land folder change"). On Haiku, job 2 expiry kept "use /legacy/orders/ for order calls" for `shop/orders.py` alone, the one file session 1 edited, and session 2's new file never got the rule. Two asks were tried in a scratch clone and not landed: an ask to widen the rule (behaviour passed 2 of 8 Haiku runs: Haiku's first tag was mostly refused, and the ask never followed a block), and the same ask after a retry (3 of 8: Haiku kept the one file in about half its answers). Keeping it for the folder passed 6 of 8. *Mine*, how:
    - a plain rule (no `task`, `moment`, `guard`, `replace` or lesson; `until` and `anchor` are kept as they are) whose one glob is a file on disk inside a folder, with no wildcard, is kept for `folder/**` when neither its path nor its file name is a word of the turn's prompt. That is checked with `lessons.marked` against digests in the prompt note's `paths`, so no prompt text is kept. A word names the file also as `@path`, `./path`, `path:12` or with `\`. A prompt too long to mark whole, or a note from before this change, counts as naming it;
    - a file at the top stays as it is (its folder is the whole project), and so does a path the scrubber would change;
    - Claude is told once, with the `replace` that narrows it back to the one file; nothing is asked. Once per rule, and after a block only while the reply chain has had no such line, so a retry's kept rule is told too but never twice;
    - the bar fixture of `/nsit-rules` (`tests/fixtures/prompt_hook_main.json`) was recorded again for it, with the person's yes: every prompt note gains `paths` and `cut`;
    - fix round 1 (the unit's review, 8 Dec): a file a live rule is already kept for alone is never widened, so after a replace back to it a re-tag stays a plain repeat; with the end ask, the told line goes inside that ask, which names `scope="folder/**"`, so its one replace keeps the folder; a widened rule gets no wide-scope ask in the same block.
  - **The night of 8 Dec** (the person's call: "no interactive run tonight, i do it in the morning with my own setup. land the scrubber and verb list units when they pass review. if the scrubber review finds a real leak that main does not have, send it back to finishing for one fix, anything else is a known limit. a fix from job 4 you review and hold for me. when the full set table comes, put the results per job in the readme with the commit and the causes of the fails. skip the source name item"):
    - the full set runs on `5b5008d`;
    - units landed after it (the scrubber operators, the finishing session's replace-form unit) are measured only by their own runs, and land after review on the same terms as the scrubber (the person, 8 Dec);
    - the README's results name the commit they ran on;
    - the forbids verb list (write, create and add count as changing files) is held, not landed (the person, 8 Dec: "hold the verb list patch, do not land it tonight, i decide after the full set reports"). Its review found nothing open. Its two notes are in the spec's Finishing list for that decision.
  - **The reminder fix's goal** (the person's call, 7 Dec: "goal for the reminder fix, record it: on final main every variant passes at least 2 of 3 with the plugin, job2 expiry a and b at 3 of 3, nothing that was 3 of 3 drops, and nothing i say is lost silently. job 5 is building it. after it lands the full set runs again, the job 4 session runs it. job4 failure secret c stays reported with its cause, do not loosen its permission list"):
    - on final main, every variant passes at least 2 of its 3 plugin runs;
    - job 2's expiry variants a and b pass 3 of 3;
    - no variant that passed 3 of 3 drops;
    - nothing the person says is lost silently;
    - the job 5 session builds the fix. Once it lands, the job 4 session runs the full set again;
    - job 4's variant c (`job4-failure-secret`) stays reported with its cause, and its permission list isn't loosened.
- **Scope** (the person's call, 7 Dec: "we ship what the kit requires and use our time on that: the six jobs, never keep a secret, the README, the video, the work log, check passing. order: what works against the brief first, then job 5, .env values, README for jobs 2 to 5 and a name in who said it, then my interactive run, then the items that protect a scored job. extensions, the full run set and polish only if time remains after all that is in and proven"). "Against the brief" means "the branch merged rule and job 5's refused reversal", which the builders already had (the person, 7 Dec). The full run set later became required (above), so only the Extensions and polish wait on time. Where each item stands is in `notes/spec.md`, "Scope".
- **The new secret-name parts' reach** (`auth::verify_token`, `session: AsyncSession`, a guard like `npm run auth:generate-keys` losing its tail) goes on the Finishing list (the person's call, 7 Dec: "yes finishing name parts"). Pinned as a known limit, not narrowed (8 Dec, §15).
- **`/nsit-rules`, one read-only screen of what the plugin kept** (the person's call, 8 Dec: "one screen where a person sees what the plugin kept and where. from that patch keep only the rules command, read only, drop remember. words typed after the command must do nothing, and every other prompt stays byte for byte as on 6f7dbd6"). It is cut from the parked skills patch (rules and remember, built on `3cfe8ce`). The `remember` skill and its hook path are dropped.
  - **Typed only:** `disable-model-invocation: true`, as in the parked patch, whose probe found that a session that types nothing doesn't see the skill's name or description.
  - **Its name** (the person's call, 8 Dec: "Rename the skill"). A plugin skill also runs by its bare name, "unless another command already uses that name" (doc, skills). The probe (Haiku, two runs, never scored, 8 Dec) showed that bare `/rules hello` ran the skill. The prompt hook fired first and got the line as typed. UserPromptExpansion fired after it, naming `never-say-it-twice:rules`, so the prompt hook can't learn in time which skill ran. A bare `/rules` can't be told from a project's own `/rules`, so the skill is `nsit-rules`, *mine* from the person's example, after the plugin's `nsit` prefix. The hook takes both `/nsit-rules` and `/never-say-it-twice:nsit-rules`, at the very start of the line, then a space, a tab, a line break or the line's end. *Mine*, after slice 3's landing review: not any Unicode space (`\s` also takes a no-break space, U+2028, `\x85` and `\x1c`–`\x1f`), since none of those was probed. The bar pins four of them on the plain path. A second probe (Haiku, four runs, never scored, 8 Dec, after the review's note) showed that this exact match agrees with Claude Code. ` /nsit-rules hello` (a leading space), `/NSIT-RULES hello` and `/Never-Say-It-Twice:nsit-rules hello` ran no skill: no expansion event fired, and the line reached Claude as plain text. Only `/nsit-rules hello` ran it. So those lines rightly take the plain path, and the bar pins them there.
  - **Words after it do nothing** (the person's call, 8 Dec: "Ignore, show table"). The hook gets the line as typed ("the hook receives that line as you typed it rather than the expanded skill content", doc, hooks). A hook "can't replace the prompt" (doc, hooks). With no placeholder in the skill, "Claude Code appends `ARGUMENTS: <your input>`" (doc, skills), and no field drops them. So:
    - *Mine*, the plugin side, enforced: for that line the prompt hook starts a new turn (the changed-files mark is cleared), closes the proposal window with nothing applied, as any prompt does, and removes the session's prompt note. It prints nothing and reads none of the words: no `nsit allow` grant, no `yes`, `accept` or `reject`, no task rule, no nomination. The line is matched outside `_safely`, so an error in a step can't send it down the plain path.
    - With no note, the Stop hook keeps no tag in that turn (logged as "no prompt note"), learns no lesson and asks for no tag. A refused or misplaced tag is still told back once, as on main.
    - Claude's side, not enforced: the skill tells Claude to ignore an `ARGUMENTS:` line and show only the table. A known limit, kept here: a model could still act on those words, though the plugin keeps and grants nothing for them.
  - **`Read` scoped to the plugin's two folders** (the person's call, 8 Dec, first relayed by slice 3 after its landing review as "fix read first", then: "scope read to both plugin folders, the rules folder and the never-say-it-twice folder, since the table also reads tasks.md and state.json there. show with one run that the table still fills with no permission prompt"). `allowed-tools` is `Read(.claude/rules/nsit/**), Read(.claude/never-say-it-twice/**), Bash(ls .claude/rules/nsit)`. A path with no leading `/` is "relative to current directory" (doc, permissions); the docs don't say what a skill's `allowed-tools` resolves it against. `allowed-tools` only pre-approves: "lets Claude use the listed tools without prompting you", and "Claude can still call tools that aren't listed, under your permission settings" (doc, skills). A bare `Read` "matches all file reads", so it would pre-approve reads outside the project, such as `~/.ssh`, while the skill runs. Rule text can come from a cloned repo's rule files, so an instruction-like rule could get such a file read without a prompt. File reads need no prompt "within the working directory" (doc, permissions), so inside the project the scoped rules add no new reach, and a read anywhere else gets the session's usual permission check.
  - **The table** is the parked patch's (the person's call, 8 Dec: "rules has no script, claude reads the rule files and prints the table"). *Mine*: one `Kept in:` line under it names the rule files, for "and where".
  - **The bar's proof:** every eval scenario prompt, the three blind sets and twenty lookalike lines go through the prompt hook, in an empty project and in one with kept rules. What Claude sees and the note (the date aside) must equal the hook's output on main without this change (`tests/prompt_hook_outputs.py`). The fixture is recorded on main as it stands just before this patch (the person's call, 8 Dec: "record the fixture on main as it stands just before your patch, not on 6f7dbd6"). No change to `hooks.json`, and nothing under `evals/`.
