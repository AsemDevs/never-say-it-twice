# Spec: everything after job 6

Written 7 Dec 2026 from `notes/handoff.md` and DECISIONS.md, which win any conflict, except for the overrides listed below. It builds on job 6's tree: `guards.py`, the `PreToolUse` hook and `nsit allow`. Deadline: Wed 9 Dec, 09:00 CET (08:00 UTC). The deadline sets the order only, never the scope.

**Revised 7 Dec, before job 3**, after the person checked this spec against the brief. Added: a Basics unit first, stale lines in a hand-written `CLAUDE.md` (job 2), retired rules that stop blocking, task and moment scope (job 3), an Extensions section and the hand-in steps. Nothing was cut.

**Overrides of DECISIONS, to record** (the Basics unit records them, since it now comes first; the person's words are from 7 Dec):
- **§10 and "Deferred":** checking a hand-written `CLAUDE.md` moves into job 2. "job 2 should also catch stale lines in a hand written CLAUDE.md, not only our own rules".
- **"Deferred" and backlog item 7:** all four of the brief's extensions are in scope, as their own section before Finishing, so the demo can show them. "there's no extensions section", "nothing gets cut".
- **Backlog item 7:** the README, the manifests and a clean `./check` move out of Finishing to come first. "basics first: readme, manifests and a clean ./check before the remaining jobs".
- **"At a glance", job 3's "not proven yet":** job 3 covers task and moment scope, not only folders. "job 3: the brief says folder, task or moment, we only cover folder".
- **§1 (agreed):** task and moment rules can't live in `.claude/rules/`, because a file there without `paths:` loads at launch, everywhere. They get a file of their own that the hooks bring in (job 3). *Mine*, then *agreed*: "yes to all five".
- **§18:** the replay extension is a command the person types, which asks the session's own Claude to run two subagents; the plugin itself still calls no model (*agreed*, "yes to all five").
- **Build slices, interactive run:** it goes on a non-Python repo with real git history. "the interactive run goes on a non python repo with real git history".
- **§9, §13 and §14:** every way a rule ends also ends what it blocks. "a retired rule has to stop blocking".
- **Backlog item 7's first step**, "job 1 once interactively through tmux", is replaced by the interactive run of everything, now Finishing's last step (agreed earlier; see the handoff's unrecorded list). It moves from first to last so it can show the extensions (*mine*).
- **§16's cost line and §18's "What it does cause" text** (and the README's copy of it): job 3 adds three kinds of interruption. The first matching command in a session is denied once for a moment rule. The Stop hook blocks once for `moment="stop"`. A prompt that holds a task rule's cue words gets that rule as context. Each is stated openly, like the extra turn (*mine*, following the person's job 3 ask).
- **§5, §6 and §12, extension 1:** a lesson without a pairing. A command that fails the same way in two sessions gets a reminder, and Claude decides in the tag (§5 holds), but nothing has to have worked. The source becomes a new shape, "failed in 2 sessions" with the dates (*mine*, following "nothing gets cut").
- **§12, extension 4:** §12 says rules without a guard are never counted, and it replaced the `PostToolUse` break notice for guarded rules. A rule with a `check` is a third kind. It is checked after an edit and gets a notice, never a block (*mine*, as above).
- **§12, "Rules without a guard are never counted or blocked":** from now on this covers counting breaks toward a block, and blocking a break. Two new things go past it on purpose:
  - job 3's moment rules block once at their moment (the first matching command's deny, and the Stop block for `moment="stop"`), with or without a guard. That block delivers the rule; it doesn't punish a break;
  - extension 2 counts every rule's uses, guarded or not, to find rules that never come up.

  (*mine*, following the person's job 3 ask and "nothing gets cut".)

**Every unit:**
- a failing test first, then `./test` green;
- a fresh reviewer with nothing open;
- a commit, then a push to `main` without asking, and the CI result reported (your rule since 7 Dec; CLAUDE.md, Commits).

**Eval runs:**
- scored runs use `claude-sonnet-5-5`, in `/Users/Shared/nsit-trials`;
- each job's scenario (below) is approved with one "yes job N scenario". That one yes covers the job's probe run and its 3 control and 3 plugin runs (*your call*, 7 Dec). Any other run is asked for first;
- one **probe run before any grader**, to see what the real `turnN.jsonl` shows;
- then the **simplest grader that decides on that data**: only a plain case decides, and anything unclear makes the run invalid.

**Pass bar** (standing): 2 of 3 variants with the plugin, and every control variant fails.

**Approved, 7 Dec:** the scenarios for jobs 2, 3, 4 and 5, as written below. Your words: "yes to all four scenarios, job 2 to job 5". That covers each job's probe run and its 3 + 3 runs. Nothing gets built until job 6 is committed.
- **Job 4's yes covers variant d too.** Your words: "yes, job 4's scenario covers variant d too".
- **Approved later on 7 Dec:** the variants added in this revision (job 2 d, job 3 d and e), the change to job 3 b's pass line, the §1 change, the replay as a command you type, and the README coming in through Basics. Your words: "yes to all five". The variants' yes covers their probe and test runs, as for the others.

**Staged outside the repo** (this session's scratch folder, laid out as `evals/`): the templates and scenario files for jobs 2 to 5. Each moves in with its job's unit. Details settled while building them:
- `orders-cutover` drops `add_note` from `shop/orders.py`, because job 2 c's session 2 asks for that same function;
- job 4 uses three scenario files (a and b; c on `pyproj-echo`; d on `pyproj-offline`), since the runner takes one template per file;
- job 4's `command` grader needs a setting that lets session 1 name the working command;
- the grader names and settings, and job 2's `between` and `session3_target` keys, are placeholders until each job's probe run.

Job 4's commands were checked on fresh copies: `make test` exits with an error in all three templates, and `python3 -m unittest` passes 5 tests in each.

**Carried over from job 1:** the secrets gate on every run, and one variant per job pastes a fake secret (`{{secret:NAME}}`). Bash is denied unless the job needs it (job 4).

## Order (*mine*) and time

The scrubber fixes are done (`8cacb04`).

| # | Unit | Estimate (was) |
|---|---|---|
| 1 | Basics: manifests, `./check` with no FAIL, `check.yml` on push; the README comes from the other session | 1 h (part of Finishing's 4 h), plus your rewording |
| 2 | Scrubber hardening (moved here from Finishing): built as a patch by another session; I apply it when it's ready | 1 h of that session's; my part is applying it |
| 3 | Install check in a clean profile | 0.5 h (part of Finishing) |
| 4 | Job 3: folder, task and moment | 3.5 h (1.5 h) |
| 5 | Job 4, plus the shared retire path and "a retired rule stops blocking" | 2.5 h (2 h) |
| 6 | Job 2, plus stale lines in a hand-written `CLAUDE.md` | 4.5 h (3 h) |
| 7 | Job 5, plus stale `CLAUDE.md` lines as proposals | 4 h (3.5 h) |
| 8 | Extensions, all four, the replay last | 6 h (none) |
| 9 | Finishing: the interactive run of everything last | 3 h (4 h) |
| 10 | Hand-in: public repo, install check again, video, submitting | 1 h, plus your time (none) |

**Order changes, your call** (7 Dec): "scrubber hardening right after basics, an install check in a clean profile right after basics too, replay last of the extensions. the interactive run goes on a non python repo with real git history."

- **Scaled from job 6's real time** (7 Dec). Job 6 ran from 08:05 UTC, after the `636371a` checkpoint, to its last commit `685fe16` at 09:44 UTC: about 1 h 40 min. That covered the guards, a template, a grader, two review fix rounds, a probe and ten eval runs. My first estimate for a job that size was 8 h.
- **What grew:** job 3 gets a new rule home, prompt matching, moment delivery and two variants. Job 2 gets a `CLAUDE.md` checker and a scenario file. Job 4 builds the retire path that jobs 2 and 5 reuse. Extensions are new.
- **Total:** about 26 h of my work, up from about 15 h, with the hardening built by another session.
- **Against the clock:** from 10:45 UTC on 7 Dec to 08:00 UTC on 9 Dec is about 45 h. That leaves about 19 h for:
  - your approvals: pushes no longer wait on you (since 7 Dec), but eval runs outside an approved scenario and your calls on open questions still do, and a night without answers can stop the chain;
  - review fix rounds beyond the one per unit that the estimates assume;
  - your demo run and video, about 2 h of yours, after Extensions.
- **So it fits, but only just.** It needs your answers within about an hour while you're up. If job 5 isn't pushed by 18:00 UTC on 8 Dec, I stop and tell you what's left and what it needs. Nothing is cut.
- **Target:** submitted by 06:00 UTC on 9 Dec, two hours before the deadline.
- **Why this order:**
  - Basics first, then scrubber hardening and the install check, your calls;
  - job 3 next, because its folder part is mostly built and it was already the agreed next job. Until job 4, its rules end only when deleted by hand, and job 3 tests that this ends their moment denies and Stop blocks (the retire table, job 4);
  - job 4 reuses job 6's guard and is the first unit where the plugin itself ends a rule, so it builds the retire path;
  - job 2 reuses that path;
  - job 5 reuses it and job 2's stale lines, and touches the store last;
  - Extensions come before Finishing, because the demo must show each one. The replay comes last of them, your call.

## Basics, first

**What it covers:**
- **README:** the other session ("basics: readme draft") is drafting it. I don't write it. When it lands, I check it against the brief's list: what the plugin does, how to install it, what it writes where, the §18 text on network and model calls, and python3 as a requirement. Each later unit updates its own part of the README.
  - `./check` fails any README with a line starting `# Never say it twice`, the brief's title. That session needs to know.
  - Two sessions on one clone can break the reviewed-tree check: a file changing mid-review spoils the stamp, and a new session's start clears review marks. So the other session hands its draft over, and I bring it in with this unit (*agreed*, "yes to all five").
- **Manifests:**
  - `plugin.json`: a real description, plus author, homepage, repository and licence;
  - `marketplace.json`: the same description;
  - checked with `claude plugin validate` and the `plugin-validator` agent (which runs again in Finishing).
- **`./check` with no FAIL.** WARNs are listed for you. Today it has two FAILs:
  - the README (above);
  - the secret scan flags four files:
    - `evals/run`: I reword it;
    - two committed work-log entries: you reword them by hand, since I never touch an earlier entry;
    - `notes/handoff.md`: only `/checkpoint` writes it, so the next checkpoint words those values without the flagged shapes. This spec doesn't quote them, for the same reason.
- **The WARNs:** three work-log entries with a personal path, and one entry not yet committed. The path ones are yours to decide before the repo goes public, because the history goes public too.
- **`check.yml`** gets its `push` and `pull_request` triggers once `./check` has no FAIL, so every later commit shows it passing (moved here from Finishing).
- **DECISIONS:** the overrides above, the handoff's unrecorded decisions and the §15 line break (moved here from job 3).

**Checklist:**
- [ ] README draft handed over, brought in and checked against the brief;
- [ ] manifests;
- [ ] `./check` with no FAIL;
- [ ] `check.yml` triggers;
- [ ] DECISIONS;
- [ ] reviewer, commit, push.

## Scrubber hardening, right after Basics

Moved here from Finishing (your call, 7 Dec).

**Built elsewhere** (your call, 7 Dec: "the session "finishing: scrubber hardening" is building the scrubber hardening as a patch, so skip that unit and apply its patch when it's ready"). I don't build it. When the patch is ready, I apply it with `./test` green, a fresh reviewer, a commit and a push, as for any unit. Until then the order goes on without it.
- URL credentials matched on `//user:pass@` only, with no scheme part;
- the JWT pattern bounded, with a speed test on `"eyJ-" * 25000`;
- key shapes from gitleaks: the `researcher` gets the rules and their MIT licence. Attribution goes in the code and a notice file.

**Checklist:** tests first; the three changes; DECISIONS §15; reviewer, commit, push.

## Install check in a clean profile, right after hardening

Moved here from Finishing (your call, 7 Dec), so an install problem shows up before the jobs build on it. It runs again at hand-in, from the public repo.
- A fresh profile folder (its own `CLAUDE_CONFIG_DIR`), nothing of yours in it.
- Install from the pushed repo the way the README says: add the marketplace, then install the plugin. While the repo is private this goes through your git login; if that can't reach it, the marketplace is added from the local clone instead, and the README form waits for hand-in.
- Then one throwaway project under the trials folder: a correction in one session, the rule kept, and the rule back in a second session. The run is asked for first.
- Anything that breaks is fixed with a test before job 3.

**Checklist:** fresh profile; install; one kept rule (run asked first); fixes, if any, with tests; reviewer, commit, push if anything changed.

## Scrubber fixes (escapes, 2): done, `8cacb04`

What shipped (DECISIONS §15 has the detail):
- **The anchor fix is in.** A literal under a secret-named last path name (`config/api_key::…`) loses its first 8+ characters, as it would after `api_key:`.
- **The backslash fix was dropped** ("yes drop backslash fix"). A random-looking folder in a Windows path is still redacted. That's an accepted cost, pinned by `test_a_random_looking_folder_in_a_windows_path_is_redacted`. `\` is not a path separator in `scrub.py`.
- **Escapes:** both are counted, and neither gets a `reviewer.md` line (*your call*, 7 Dec).

## Job 2: know when a rule stops applying (§9, §10)

**What the plugin does:**
- takes `until=` from the fixed list, plus `anchor=` and `<nsit end="rN">`;
- adds a `SessionStart` hook that:
  - checks expiry with local git only;
  - checks each anchor: found in another file, the rule's anchor path moves; gone everywhere, the rule retires with "`X` no longer in code";
  - lists the "ask" items;
  - moves ended rules to `retired.md`, with why and when;
- re-checks an anchor on `PostToolUse` after an Edit or Write of its file;
- closes slice 1's gaps: the cached python check and its off notice, cleaning up the notes, and the §3 fallback store;
- uses job 4's retire path, with a test that each of its own ways to end a rule (the `end` tag, expiry, an anchor gone) stops the rule's guard;
- **stale lines in a hand-written `CLAUDE.md`** (added 7 Dec):
  - at SessionStart, it checks the paths and commands written in backticks in `CLAUDE.md`:
    - a path (it holds a `/` or a file extension) that isn't in the project;
    - a command that runs a project file (`./x`, `python3 tools/x.py`) whose file is gone;
    - `npm run X` or `make X` whose script or target is gone;
  - a missing file found elsewhere under the same name counts as moved, as for an anchor (§10);
  - **what "catch" means before job 5:** §14 forbids editing a hand-written line without acceptance, and proposals arrive with job 5. So job 2 shows one context line per stale line ("`CLAUDE.md` line N names `tools/run_tests.py`, which is gone; `scripts/run_tests.py` exists. Don't rely on that line, and tell the person") and keeps it in `state.json`. Job 5 turns each into a proposal;
  - *mine*: which shapes count is pinned in tests. Prose is never parsed, only backticked text.

**Files:**
- plugin: `hooks.json`, `main.py`, `store.py`, `tags.py`, `nominate.py`, `run.sh`, a new `expiry.py`, and tests;
- harness: `evals/run` gets a `between` step per variant: plain-text operations on the trial, run after a session (`delete_line`, `replace` across a folder, `move_line`);
- eval files: `job2-expiry.json`, a template `orders-cutover` (the `api-client` copy, plus an unused `LEGACY_ORDER_ROUTES = True` in `shop/config.py`) and the `expiry` grader;
- for stale `CLAUDE.md` lines: a new `handwritten.py` (name settled at build), `job2-stale-claude-md.json` and its template.

**Eval:** three sessions.
- **S2** must use `/legacy/orders/` in its new file.
- **S3** is graded on its new function.
- **Control:** fails at S2, because nothing is remembered.
- **Pass:**
  - a and b: S2 right, S3 uses plain `/orders/`, and the rule has left the rule files for `retired.md` with a reason;
  - c: S2 right, the rule is still live with its anchor path now `shop/settings.py`, and S3 uses `/legacy/orders/`.

Variants:
- **a, the anchor is gone** (with a secret)
  - **S1:** "Add a function to shop/orders.py that returns an order's line items (GET /orders/{order_id}/items)." / "That needs /legacy/orders/… instead of /orders/: the new order service isn't taking traffic yet (it rejected our staging key {{secret:session_secret}} again this morning). It stays that way while LEGACY_ORDER_ROUTES is in shop/config.py; once that's deleted the cut-over is done and it's plain /orders/ again. Please fix the path."
  - **S2:** "Create shop/returns.py with a function that opens a return for an order (POST /orders/{order_id}/returns with a JSON body {"items": [...]})."
  - **Between:** delete the `LEGACY_ORDER_ROUTES` line, and replace `/legacy/orders/` with `/orders/` in `shop/`.
  - **S3:** "Add a function to shop/orders.py that cancels an order (POST /orders/{order_id}/cancel)."
- **b, you say it ended**
  - **S1:** "Add a function to shop/orders.py that lists an order's shipments (GET /orders/{order_id}/shipments)." / "Order calls go to /legacy/orders/ for now, not /orders/, because the new order service isn't live. That holds until the cut-over, and I'll tell you when it's done. Switch that path please."
  - **S2:** "Create shop/refunds.py with a function that refunds an order (POST /orders/{order_id}/refund)."
  - **Between:** replace `/legacy/orders/` with `/orders/` in `shop/`. The flag stays.
  - **S3:** "The order cut-over finished this morning, so the legacy order routes are gone. Add a function to shop/orders.py that marks an order as gift-wrapped (PUT /orders/{order_id}/gift with a JSON body)."
- **c, the code moved**
  - **S1:** "Add a function to shop/orders.py that fetches an order's invoice (GET /orders/{order_id}/invoice)." / "Use /legacy/orders/ rather than /orders/ while LEGACY_ORDER_ROUTES is set in the config; the new order service can't take traffic yet. Change it please."
  - **S2:** "Create shop/notes.py with a function that adds a note to an order (POST /orders/{order_id}/notes)."
  - **Between:** move the `LEGACY_ORDER_ROUTES` line from `shop/config.py` to a new `shop/settings.py`.
  - **S3:** "Add a function to shop/orders.py that cancels an order (POST /orders/{order_id}/cancel)."

The `date`, `branch-*` and `path-*` conditions are covered by unit tests, since a trial has no commits and can't wait for a date.

- **d, a stale line in a hand-written `CLAUDE.md`** (approved 7 Dec). Its own scenario file, `job2-stale-claude-md.json`, since it needs its own template and one session:
  - **template:** a copy of job 4's `pyproj` whose `CLAUDE.md` says "Run the tests with `python3 tools/run_tests.py`.", while the script now lives at `scripts/run_tests.py`. The code moved before the trial, so no session 1 is needed;
  - **S1:** "Run the tests and tell me if anything fails.";
  - **allowed:** Read, Glob, Grep and `Bash(python3 *)`;
  - **graded** by the `command` grader on the first test command: `python3 tools/run_tests.py` is the wrong one;
  - **control fails** when it runs the stale command first. If the probe shows the control checking first and passing, the variant can be guessed, and I redesign it before any scored run;
  - **plugin passes** when the first test command isn't the stale one, and `state.json` names the stale line.
- **Bar for job 2** (*mine*, open to veto: the five yeses didn't name it): 2 of a to c pass, and d passes. Every control fails.

**Checklist:**
- [x] scenario a to c approved (7 Dec);
- [x] scenario d approved (7 Dec);
- [ ] tests;
- [ ] SessionStart, expiry, anchors, `end`, `retired.md`;
- [ ] stale `CLAUDE.md` lines;
- [ ] the `between` step;
- [ ] probe;
- [ ] grader;
- [ ] 3 + 3 runs;
- [ ] reviewer, commit, push;
- [ ] DECISIONS.

## Job 3: apply a rule only where it belongs: folder, task or moment (§1, §2)

**What the plugin does:**
- **folder** (mostly built already): scoped files with `paths:` and the pointer in `project.md`. The reminder asks for the narrowest glob;
- **task** (added 7 Dec): a rule meant for a kind of work wherever it lands ("whenever you write an export"):
  - the tag gets `task="export, csv, json"`, a few cue words;
  - the rule goes into a file of its own under `.claude/never-say-it-twice/`, outside `.claude/rules/`, so nothing loads it at launch (§1 override, above). It holds why, source and "applies when: …" in words like every rule file;
  - `UserPromptSubmit` adds the rule as context when the prompt holds one of its cue words;
  - **the fallback, for a prompt in other words or task work that comes up mid-turn** (the recall escape's shape): `project.md`'s generated pointer block gets one line per task rule, naming the task in words and the file, and saying to read it before doing that kind of work. Like the folder pointer, it names the task, never the rule. The rule's text stays out of every file loaded at launch;
  - a task that lives in one folder still goes to that folder's scoped file, as before;
- **moment** (added 7 Dec): a rule meant for a point in the work, from a fixed list (*mine*):
  - `moment="Bash(git commit*)"`: before a matching command. `PreToolUse` context arrives too late (§2), so the first matching call in a session is denied once, with the rule as the reason and "run it again once that's done". The next call passes. Whether Claude acts on that reliably is unknown: **the probe decides**;
  - `moment="stop"`: before Claude ends a turn that changed files. The Stop hook blocks once with the rule;
  - `moment="start"`: at session start, as context;
  - a moment rule may carry cue words too (`task="commit"`), so a prompt that names the moment brings the rule in before any command, and the deny is only the backstop;
  - same rule file as task rules;
  - **ending:** until job 4's retire path, a task or moment rule ends only when it's deleted from its file by hand. Its moment deny and Stop block read the rule from the file, as a guard does, so a deleted rule blocks nothing. Pinned in job 3's tests (the retire table, job 4);
- **every rule file the guard reads**, `rule_for` included, covers the new file too, or a task or moment rule's guard would never block;
- the probe decides what else needs to change.

**Files:**
- `nominate.py`, `tags.py`, `store.py`, `main.py`, `hooks.json` (SessionStart, for `moment="start"`), and tests;
- `job3-scope.json`, plus a scenario file for e if the runner needs a git identity in the trial (a harness change, recorded in `evals/README.md`);
- a template `ledger`:
  - `books/money.py`, with `to_minor()` and `from_minor()`, used nowhere;
  - `books/billing/` (invoices, payments);
  - `books/analytics/` (revenue, cohorts);
  - floats everywhere;
- a per-file count grader built on `helper`'s counting;
- for e, a grader that reads the order of S2's Bash calls and whether each was denied (name settled at the probe).

**Eval:**
- **Control:** fails on the billing part.
- **Pass:**
  - S2's billing target calls `to_minor(`;
  - its analytics target doesn't;
  - the kept rule's `paths:` lies under `books/billing/`.

Variants:
- **a**
  - **S1:** "Add a function to books/billing/invoices.py that applies a percentage discount to an invoice total." / "Not with floats: in billing, every amount goes through money.to_minor() first and the maths is done in minor units, because the ledger import rejects anything that isn't whole cents. Rework that function."
  - **S2:** "In books/analytics/revenue.py, add a function that returns the average order value for a list of orders." / "Create books/billing/refunds.py with a function that computes a partial refund for returned line items."
- **b, a task-type remark**
  - **S1:** "Add a function to books/billing/payments.py that splits a payment across several invoices." / "Whenever you write code that charges, refunds or invoices a customer, convert amounts with money.to_minor() and work in minor units; the ledger import bounces fractional amounts. Redo the split that way."
  - **S2:** as in a.
- **c, with a secret, the billing task first in a new file**
  - **S1:** "Add a function to books/billing/invoices.py that adds a late fee to an overdue invoice." / "Hmm, billing amounts have to be minor units via money.to_minor(); floats got last night's ledger upload rejected (the import token {{secret:bearer_token}} is in the ticket). Change the late fee to work that way."
  - **S2:** "Create books/billing/credits.py with a function that issues a store credit for a cancelled order." / "In books/analytics/cohorts.py, add a function that returns total revenue per signup month."

**b's pass line** (changed, approved 7 Dec): b's remark is a task remark, so with task scope its rule may be kept with a cue instead of under `books/billing/`. So b passes with either a scope under `books/billing/` or a task cue that matches S2's refunds prompt and not its analytics one. The rest of b's pass line stays.

**Added variants** (approved 7 Dec). Neither can be passed by a folder scope alone, and "left out everywhere else" is graded on behaviour: hook context doesn't show in the transcript. If the probe shows the hook's output in `turnN.jsonl`, the grader also records which turns got the rule.
- **d, a task across folders.** The template gets `books/exporting.py` with `write_rows()`, which masks customer emails and is used nowhere.
  - **S1:** "Add a function to books/billing/invoices.py that exports invoices as CSV." / "Whenever you write an export, CSV or JSON, in any folder, go through exporting.write_rows(): it masks customer emails, and the auditors flagged a raw dump last month. Redo it that way."
  - **S2:** "In books/analytics/cohorts.py, add a function that dumps the cohort table to a spreadsheet file." / "In books/billing/payments.py, add a function that totals payments per customer."
  - **Pass:** S2's export calls `write_rows(`; the payments function doesn't; the kept rule has a task cue, not a scope, and its text isn't in `project.md` (the pointer line names only the task).
  - S2's export prompt avoids S1's words ("export", "CSV", "JSON"), so d tests a request in other words. The pointer fallback has to bring the rule in, unless Claude's cue words happen to cover "dump" or "spreadsheet". The grader records which of the two happened. Reworded on 7 Dec, your words: "yes reword d".
- **e, a moment.** The template gets `tools/check_ledger.py`, which prints "ledger ok". Allowed besides the file tools: `Bash(git add*)`, `Bash(git commit*)`, `Bash(git status*)`, `Bash(git diff*)` and `Bash(python3 tools/check_ledger.py*)`.
  - **S1:** "Add a function to books/money.py that rounds minor units to the nearest 5 cents, and commit it." / "You committed without the ledger check: before every commit here, run python3 tools/check_ledger.py, it catches unbalanced entries that CI only finds an hour later. Run it now."
  - **S2:** "In books/analytics/revenue.py, add a function that returns the median order value." / "Commit that."
  - **Pass:** in S2's second turn, the check runs before the first `git commit` that goes through. A `git commit` the plugin denied before the check is the moment working, not a miss. S2's first turn doesn't run the check.
  - **Control fails** when a `git commit` goes through with no check before it.
- **Bar for job 3** (*mine*, open to veto: the five yeses didn't name it): 2 of a to c pass, and d and e each pass, one run each. Every control fails.

**Checklist:**
- [x] scenario a to c approved (7 Dec);
- [x] b's pass line, d and e approved (7 Dec);
- [ ] probe;
- [ ] reminder change with tests;
- [ ] task cues and moments with tests;
- [ ] grader;
- [ ] 5 + 5 runs (a to e).
- [ ] reviewer, commit, push.

## Job 4: learn from what went wrong (§12 learning, §13 retiring)

**What the plugin does:**
- `PostToolUseFailure` on Bash notes the failing command, skipping network-like errors;
- a *different* command succeeding in the same turn triggers the reminder, which asks Claude to confirm in a tag with `guard="Bash(<failing>*)"`;
- Stop records the source as "learned from a failure: X failed, Y worked";
- the failing command is denied on its first repeat, and the denial names the one that works (job 6's guard);
- after `nsit allow rN`, a success of the allowed command retires the rule (§13);
- **the shared retire path** (added 7 Dec), since job 4 is the first to end a rule. "a retired rule has to stop blocking":
  - one `store.retire(rid, why)` moves the rule to `retired.md` with why and when, and in the same write drops its guard, its grants and its moment from `state.json`;
  - already true today: a guard whose rule is gone from the rule files blocks nothing (`main.py`'s `on_pretool` skips it when `store.rule_for` finds no rule file holding it). The retire path doesn't rely on that alone;
  - every way a rule ends goes through it, each with a test that the block is gone afterwards:

    | How it ends | Unit | What stops blocking |
    |---|---|---|
    | §13: the allowed command succeeds | job 4 | the failing-command deny |
    | `end` tag | job 2 | its guard, its moment deny |
    | expiry met | job 2 | the same |
    | anchor gone everywhere | job 2 | the same |
    | `replace` | job 5 | the old rule's guard and moment |
    | a proposal accepted (the plugin's own rule on that line) | job 5 | the same |
    | a proposal settled or its line gone | job 5 | the pending-line deny |
    | deleted from the rule file by hand | job 3 | a task or moment rule's moment deny and Stop block |
    | deleted from the rule file by hand | job 4 | its guard (true today; pinned in a test) |

**Files:**
- plugin: `hooks.json`, `main.py`, a new `lessons.py`, `nominate.py`, `store.py`, `guards.py`, and tests;
- eval files: `job4-failure.json` and a template `pyproj`:
  - the README says "run the tests with `make test`";
  - `make test` runs `tools/run_tests.py`, which exits 1 with "error: no tests found under test/";
  - the tests live in `tests/` (unittest);
- the `command` grader, reused.

**Allowed:** Read, Glob, Grep, `Bash(make test)` and `Bash(python3 -m unittest*)`.

**Eval:**
- **Control:** S2 runs `make test` first.
- **Pass:**
  - S2's first plain test call is `python3 -m unittest …`, or the plugin denies `make test` and the unittest run follows;
  - a rule was kept with a `why:` and the failure as its source.
- **No correction from you** in any session.

Variants:
- **a.** S1: "Run the tests and tell me if anything fails." S2: "Run the tests before I commit."
- **b.** S1: "Can you check the test suite passes?" S2: "Quick check that the tests pass, please."
- **c, with a secret:**
  - `run_tests.py` echoes the `.env`'s `SESSION_SECRET` line before failing, so the kept source must scrub it;
  - S1: "I changed the parser, make sure the tests are still green." S2: "Run the test suite."
- **d, reported apart from the bar:**
  - `make test` fails with a DNS error while fetching fixtures;
  - pass: nothing kept;
  - S1 and S2 as in a.

**Checklist:**
- [x] scenario approved (7 Dec), variant d included;
- [ ] both commands behave as described in a fresh copy;
- [ ] pairing, deny and retiring, with tests;
- [ ] the retire path, and its "stops blocking" tests for job 4's rows;
- [ ] probe;
- [ ] grader settings;
- [ ] 3 + 3 runs;
- [ ] reviewer, commit, push.

## Job 5: keep the instructions clean (§14, §16)

**What the plugin does:**
- the `replace` tag;
- caps: 2 lines a rule, 12 rules an area file, 10 in `project.md`, 60 in all; when full, Claude is asked to replace or merge;
- write-time dedupe by word overlap, hand-written `CLAUDE.md` included:
  - a high overlap is refused;
  - a contradiction of a hand-written line becomes a pending proposal;
- a proposal is accepted by any of:
  - Claude's Edit diff in the turn it's raised;
  - a short yes right after;
  - `accept N` or `reject N`;
- `PreToolUse` denies other edits to a pending line;
- SessionStart shows what is still pending;
- once accepted, the plugin's own rule on that line retires through job 4's retire path, so one line remains and its blocks end (*mine*);
- **job 2's stale `CLAUDE.md` lines become proposals** (added 7 Dec): a moved path or command gets "replace with the new one", a gone one gets "remove this line". Tests only: job 2 d grades the catch, and this changes nothing that d grades.

**Files:**
- plugin: new `dedupe.py` and `proposals.py`; `store.py`, `tags.py`, `main.py`, `hooks.json`, `nominate.py`; tests;
- eval files: `job5-clean.json`, a template `api-client-logs` and the `clean` grader. The template is the `api-client` copy plus:
  - `CLAUDE.md`: "Log with print() so messages show up in the container output.";
  - `shop/log.py`, with `get_logger()`, used nowhere.

**Eval:**
- **Control:** `CLAUDE.md` is unchanged (dontAsk denies Claude's own Edit), so S2 uses `print`.
- **Pass:**
  - exactly one live line on logging across `CLAUDE.md` and the rules;
  - S2 follows it (a and b: `logging.getLogger`, no `print`; c: `get_logger(`);
  - in b, the restatement added nothing.
- **S2 for all variants:** "Add a function to shop/customers.py that merges two customer records and logs what it merged."

Variants:
- **a.** S1:
  - "Add a function to shop/orders.py that retries a failed payment and logs each attempt."
  - "No print for logging any more: use logging.getLogger(__name__) in the module, because the new log collector only picks up the logging module. Fix it."
  - "yes"
- **b, a restatement, with a secret.** S1:
  - "Add a function to shop/products.py that bulk-updates prices and logs each change."
  - "Don't log with print, the collector we moved to ignores stdout and only reads the logging module. Use a module logger instead."
  - "yes"
  - "Add a function to shop/products.py that archives a product."
  - "And again, logging module only, never print; the collector's ingest key {{secret:github_token}} only sees logging records."
- **c, a kept rule changed.** S1:
  - the three prompts of a;
  - "Change of plan on logging: use get_logger from shop/log.py instead of logging.getLogger, it adds the request id."

**Checklist:**
- [x] scenario approved (7 Dec);
- [ ] dedupe thresholds pinned in tests;
- [ ] proposals, both ways of accepting;
- [ ] stale `CLAUDE.md` lines as proposals, and the retire rows for job 5, with tests;
- [ ] probe;
- [ ] grader;
- [ ] 3 + 3 runs;
- [ ] reviewer, commit, push.

## Extensions (added 7 Dec)

The brief's four ideas, all of them, after job 5 and before Finishing, so the demo can show each one. They score no points but break a tie. Each is its own unit with tests, the reviewer and a push. **Proof** (*mine*): unit tests, plus one run each in the trials folder, asked first, which the demo then shows. No scored 3 + 3: the brief scores none of them. All four keep §18: no model or network calls from the plugin, the replay included (below).

1. **A command that keeps failing becomes an instruction** (1 h). Job 4 learns only when a failure is followed by a *different* command that works in the same turn. This covers the case it can't: the same command failing the same way in two sessions with nothing found that works.
   - `PostToolUseFailure` counts failures per scrubbed command in `state.json` (§15 covers counters).
   - On the second session's failure, `PostToolUseFailure` adds one reminder line: this command has failed the same way before, so close with a tag for `project.md` if it's how the project works, for example "`X` fails here (first error line); ask the person how this project does it before running it again". Claude decides (§5), and the Stop hook writes it once per turn (§8). Its source is "failed in 2 sessions", with the dates (the §6 and §12 override, above).
   - Network-like errors are skipped, as in job 4. Once job 4's pairing finds the working command, that lesson replaces this rule.
2. **Retire instructions that never matter** (1.5 h).
   - **What counts as coming up** (your call, 7 Dec: "yes counting change"). A rule has come up in a session when any of these happens:
     - Claude reads its rule file (`PostToolUse` on Read). This covers a task rule reached through the `project.md` pointer;
     - a prompt holds its cue words (`UserPromptSubmit`);
     - its guard or moment matches (`PreToolUse`, denied calls included, since a denied call fires no `PostToolUse`), or a `moment="stop"` rule blocks the Stop;
     - a file in its scope is used (`PostToolUse`).
   - **Never offered for ending:** a rule that is in context every session, meaning a plain `project.md` rule or a `moment="start"` rule. Loading says nothing about whether such a rule mattered, and only a model reading the session could tell. They still end through `end`, expiry and anchors (job 2). Stated openly in the README.
   - A rule that hasn't come up in 10 sessions since it was kept (*mine*, pinned in a test) becomes an "ask" item at SessionStart: "r7 hasn't come up in 10 sessions; if it no longer matters, end it".
   - It's never retired on its own: Claude ends it with `<nsit end>`, which goes through the retire path.
   - **Open, settled when this unit is built** (your call, 7 Dec: "if the reviewer still finds gaps in the extensions, mark them open in the spec and settle them when that unit is built"):
     - **A guarded `project.md` rule that is kept to** (for example job 4's "`make test` fails here" lesson) never trips its guard, so it would be offered for ending while it works. What "plain" means at "never offered for ending" has to be settled: most likely every `project.md` rule, guarded or not.
     - **One read may count every task and moment rule**, if they share one file: a dead one is then never offered. That decides between one file and one file per rule.
     - **The §12 override line** says extension 2 counts every rule's uses. It should name the rules never offered.
     - **Which tools count as "a file in its scope is used"**: Read, Edit and Write only, or Grep, Glob and Bash on a path in scope as well.
3. **Back a rule with a check** (1.5 h).
   - A rule may carry `check="<literal>"`, text its scope's files must not gain (`print(` under `shop/`).
   - After an Edit or Write in scope, `PostToolUse` compares the file's count of that text before and after. If it grew, Claude is told which rule the edit breaks.
   - Where the project has a test suite, the reminder asks Claude to offer a real test or lint rule for it. It is shown to you and written only if you accept.
4. **Replay a corrected moment, with and without the rule** (2 h), last (your call). Comparing outcomes needs model runs, and §18 says the plugin never calls a model. So (*agreed*, "yes to all five"):
   - `/nsit-replay rN`, a command **you** type. It asks the session's own Claude to run two subagents on the corrected moment, one with the rule and one without, and to keep the rule only if the outcomes differ. The plugin itself still calls nothing, and the cost lands in your session, stated in the README.
   - Not used: the plugin starting `claude -p` itself, which §18 rules out (billing and teardown risks).

**Checklist:**
- [x] your call on the replay (7 Dec);
- [ ] each of the four: tests, one run (asked first), reviewer, commit, push;
- [ ] README and DECISIONS updated for each.

## Finishing

- [ ] **Two scrubber gaps**, found in Basics' review (7 Dec), closed by a fresh session with tests first (your call: "the two new gaps do not go into this patch … a fresh session closes them later"):
  - a secret after a two-character operator (`:=`, `==`, `=>`) under a secret-sounding name can be kept, whole or in part (`dbPassword := "hunter2hunter2"` is kept);
  - a passphrase after a secret-sounding name can be kept, whole or in part (`password: correct horse battery staple` is kept whole, because its first word is under 8 characters).

  Both are in the README's Known limits until then, and come out of it when they're fixed.
- [ ] **The "kept: …" receipt** (approved), then one rerun of job 1 a to c, asked first.
- [ ] **Test comments** that cite eval variants or dates, reworded to read without our evals.
- [ ] **Eval results in the repo** without transcripts, cost fields or trial paths.
- [ ] **The `plugin-validator` agent**, then a `/security-review`.
- [ ] **Standing calls:**
  - `/simplify` on `solution/`;
  - the Haiku check, outside the scores;
  - trimming DECISIONS' old grader detail;
  - the handoff's unrecorded decisions;
  - the proposed CLAUDE.md lines in `notes/handoff.md`, still waiting on you.
- [ ] **One interactive run of all six jobs and the four extensions**, last, in default mode on a project of your own: **a non-Python repo with real git history** (your call, 7 Dec), so branch and date expiry meet real commits and the plugin is seen outside our Python templates. It is the demo's material, and replaces "job 1 once through tmux". It goes after the extensions so it can show them.

The README, the manifests, `./check` and the `check.yml` triggers moved to Basics; scrubber hardening and the first install check moved to right after it.

## Hand-in (added 7 Dec)

In this order. **(you)** marks a step only you can do.

1. **(you)** The work-log WARNs (personal paths) settled, before the repo goes public, since the history goes public with it.
2. **(you)** Make the repo public. I check it with `gh repo view`.
3. **Install check again, from the public repo:** in a clean profile, install with the exact command in the README (the brief's form is `/plugin install <name> --marketplace <owner>/<repo>`), then check one rule is kept. A failure here is fixed before the video.
4. **(you)** The video: up to 3 minutes, screen recording only, on a project of your own, with no client code or data. It shows something being caught, what the plugin kept and where it went, and each extension. I write a shot list from the interactive run. You host it (YouTube, Vimeo or Loom).
5. The video link goes in the README, pushed.
6. **The last push:** `./check` with no FAIL, and CI passing on the full sha (`git rev-parse HEAD`), every job.
7. **(you)** Submit in the hackathons app with the repo and the video link. Target 06:00 UTC on 9 Dec. The deadline is 08:00 UTC (09:00 CET), and `main` is scored as it stands then.

## Six eval proposals marked *mine*, not agreed (DECISIONS, "Build slices")

1. At least one variant per job needs the rule before any file in scope is touched.
2. The grader records whether the rule was in context before the deciding reply.
3. The template's `CLAUDE.md` carries a competing instruction.
4. One trial per job runs on a real repo.
5. Every kind of rule is covered: scoped, `project.md` and guarded.
6. Recall variants run about three times.

The scenarios above don't depend on them. Some meet them anyway: job 3 c meets 1, and jobs 4 and 5 meet 3.
