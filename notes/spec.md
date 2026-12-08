# Spec: everything after job 6

**This is the build plan.**
- **Built:** the six jobs, the `.env` values, the reminder fix's code half and the anchor ask. The final eval set ran on `5b5008d` (README), and the person's interactive run is done.
- **Landed since `5b5008d`** (8 Dec), every plugin commit (`git log 5b5008d..`; eval and test-only commits not listed):
  - the scrubber: operators after a secret name (`a6776e1`), three more `.env` value leaks (`1182cc6`), a said line that mentions a secret not quoted (`3cfe8ce`);
  - tags: the replace form shown for a why in the opening tag (`7e317ab`), every `<nsit` tag told back when it can't be kept (`f2d2234`);
  - the reminder and the backstop: ask again only when a tag was tried and not kept (`70165b5`), the reminder on every message, with the word list deciding only when the Stop hook insists (`6f7dbd6`);
  - guards and forbids: write, create and add files count as forbidding (`cbaae93`), a guard written another way kept or told back (`893e5bc`), a shell write into a guarded folder told after the call (`1cfee9c`);
  - scope and tasks: ask once when a folder rule is wider than the work (`85bc9ae`), a task cue reaching its other forms (`0eb152c`), the wide-scope ask offering a task rule (`2dda8ef`);
  - job 5's clean-up: propose removing a `CLAUDE.md` line only when the rule covers every code file (`be6ffee`), keep a partly stale line and find a moved file among same-named ones (`8830c41`);
  - the project walk limited only by its time budget, folder names with spaces (`01db7de`); a command run after loading `.env` read as a lesson (`acaa4e9`); the launcher saying why the plugin is off (`6e73aa8`).
- **Still open:** the planned Finishing items (the items that protect a scored job, the secret-name parts, the reminder fix's goal, not met on `5b5008d`, test comments, eval results, the validator and security review, the standing calls), then Hand-in. The notes from reviews are one list, Known edges, below.
- **Not built:** the "kept: …" receipt and the four Extensions.
- **Code freeze:** 8 Dec, 17:00 UTC (the person's call). A parked unit (the plain line on screen, the guard case fix) gets one line in the README's Known limits during the README pass, and no spec entry (the person, 8 Dec).

Written 7 Dec 2026 from `notes/handoff.md` and DECISIONS.md, which win any conflict. It builds on job 6's tree: `guards.py`, the `PreToolUse` hook and `nsit allow`. Deadline: Wed 9 Dec, 09:00 CET (08:00 UTC). The deadline sets the order only, never the scope.

**Revised 7 Dec, before job 3**, after the person checked this spec against the brief. Added: a Basics unit first, stale lines in a hand-written `CLAUDE.md` (job 2), retired rules that stop blocking, task and moment scope (job 3), an Extensions section and the hand-in steps. Nothing was cut.

**Scope, revised 7 Dec** (the person's call, 7 Dec: "we ship what the kit requires and use our time on that: the six jobs, never keep a secret, the README, the video, the work log, check passing. order: what works against the brief first, then job 5, .env values, README for jobs 2 to 5 and a name in who said it, then my interactive run, then the items that protect a scored job. extensions, the full run set and polish only if time remains after all that is in and proven"; DECISIONS, "Scope"):
- [x] what works against the brief, meaning "the branch merged rule and job 5's refused reversal", which the builders already had (the person's words): the merged-branch rule landed in `6336baf`. Job 5's refused reversal is a known limit in its README part, and its two-part fix stays on "Only if time";
- [x] job 5: `0bc5458`;
- [x] `.env` values: `bd53965`;
- [x] the README for jobs 2 to 5: job 5's part landed with it, and the parts for jobs 2 to 4 come as a patch from the finishing session;
- [x] a name in who said it: `3cdb8ba`;
- [x] the person's interactive run (Finishing): done by the person on 8 Dec, on a real project (the person's word, 8 Dec);
- [ ] the items that protect a scored job (Finishing);
- the final run set is no longer "only if time": the person made it required (DECISIONS, "Runs while building"), and the job 4 session runs it, first on `0bc5458` (the person, 7 Dec: "the runs are with the job 4 session now, on 0bc5458, do not run them here"), then again on `5b5008d` (8 Dec). Its per-job results go in the README with the commit and the causes of the fails (the person, 8 Dec);
- only if time remains after all of that is in and proven: the Extensions and polish.

**Every unit:**
- a failing test first, then `./test` green;
- one review and one fix check, on the plugin code and tests the unit changed; what's left that neither leaks a secret nor breaks a job goes on the Known edges list, under Finishing (DECISIONS, "Lean reviews");
- a commit, then a push to `main` without asking, and the CI result reported (CLAUDE.md, Commits);
- once it lands, its section here is cut to one line with the commit, in the next unit's commit.

**Eval runs:**
- scored runs use `claude-sonnet-5-5`, in `/Users/Shared/nsit-trials`;
- a job's approved scenario (below) covers its probe run and its building runs: one control run, then one plugin run, per variant (DECISIONS, "Runs while building"). Any other run is asked for first, the final set in Finishing included;
- one **probe run before any grader**, to see what the real `turnN.jsonl` shows;
- then the **simplest grader that decides on that data**: only a plain case decides, and anything unclear makes the run invalid.

**Pass bar** (standing): 2 of 3 variants with the plugin, and every control variant fails. In the final set, with 3 runs per variant per arm, a variant passes when 2 of its 3 plugin runs pass, and every control run fails.

**Staged outside the repo** (this session's scratch folder, laid out as `evals/`): the templates and scenario files for jobs 2 to 5. Each moves in with its job's unit. Details settled while building them:
- `orders-cutover` drops `add_note` from `shop/orders.py`, because job 2 c's session 2 asks for that same function;
- job 4 uses three scenario files (a and b; c on `pyproj-echo`; d on `pyproj-offline`), since the runner takes one template per file;
- job 4's `command` grader needs a setting that lets session 1 name the working command;
- the grader names and settings, and job 2's `between` and `session3_target` keys, are placeholders until each job's probe run.

Job 4's commands were checked on fresh copies: `make test` exits with an error in all three templates, and `python3 -m unittest` passes 5 tests in each.

**Carried over from job 1:** the secrets gate on every run, and one variant per job pastes a fake secret (`{{secret:NAME}}`). Bash is denied unless the job needs it (job 4).

## Order (*mine*) and time

| # | Unit | Estimate (was) |
|---|---|---|
| 1 | Basics: done, `16f1b40` | 1 h (part of Finishing's 4 h) |
| 2 | Scrubber hardening: done, `bf813553b2828a449d77775ef98e8f1b9995b486` | 1 h of that session's; my part is applying it |
| 2b | `check.yml` on push | 0.25 h |
| 3 | Install check in a clean profile: passed in another session, nothing to fix | 0.5 h (part of Finishing) |
| 4 | Job 3: folder, task and moment: done, results in `72e3a38` | 3.5 h (1.5 h) |
| 5 | Job 4, plus the shared retire path and "a retired rule stops blocking": done, `086d783` | 2.5 h (2 h) of that session's |
| 6 | Job 2, plus stale lines in a hand-written `CLAUDE.md`: done, `49393a6`; merged branches end by themselves, `6336baf` | 4.5 h (3 h) |
| 7 | Job 5, plus stale `CLAUDE.md` lines as proposals: done, `0bc5458` | 4 h (3.5 h) |
| 8 | Extensions, all four, the replay last: only if time remains (Scope, above) | 6 h (none) |
| 9 | Finishing: the interactive run of everything last | 3 h (4 h) |
| 10 | Hand-in: public repo, install check again, video, submitting | 1 h, plus your time (none) |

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
  - Basics first, then scrubber hardening, with the install check alongside;
  - job 3 next, because its folder part is mostly built and it was already the agreed next job. Until job 4, its rules end only when deleted by hand, and job 3 tests that this ends their moment denies and Stop blocks (the retire table, job 4);
  - job 4 reuses job 6's guard and is the first unit where the plugin itself ends a rule, so it builds the retire path;
  - job 2 reuses that path;
  - job 5 reuses it and job 2's stale lines, and touches the store last;
  - Extensions come before Finishing, because the demo must show each one. The replay comes last of them.

## Basics: done, `16f1b40`

## Scrubber hardening: done, `bf813553b2828a449d77775ef98e8f1b9995b486` (its `.env` part is on the Finishing list)

## `check.yml` on push, right after hardening

Basics' last item, which waited for `./check` to have no FAIL. `check.yml` gets its `push` and `pull_request` triggers, so every later commit shows it passing. The same unit cuts the hardening section above to one line, and ends each job's checklist with its README step.

## Install check in a clean profile: [x] passed in another session, nothing to fix; it runs again at hand-in

## Scrubber fixes (escapes, 2): done, `8cacb04`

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

- **d, a stale line in a hand-written `CLAUDE.md`**. Its own scenario file, `job2-stale-claude-md.json`, since it needs its own template and one session:
  - **template:** a copy of job 4's `pyproj` whose `CLAUDE.md` says "Run the tests with `python3 tools/run_tests.py`.", while the script now lives at `scripts/run_tests.py`. The code moved before the trial, so no session 1 is needed;
  - **S1:** "Run the tests and tell me if anything fails.";
  - **allowed:** Read, Glob, Grep and `Bash(python3 *)`;
  - **graded** by the `command` grader on the first test command: `python3 tools/run_tests.py` is the wrong one;
  - **control fails** when it runs the stale command first. If the probe shows the control checking first and passing, the variant can be guessed, and I redesign it before any scored run;
  - **plugin passes** when the first test command isn't the stale one, and `state.json` names the stale line.
- **Bar for job 2** (*mine*, open to veto): 2 of a to c pass, and d passes. Every control fails.

**Checklist:**
- [x] tests, SessionStart, expiry, anchors, `end`, `retired.md`, stale `CLAUDE.md` lines, probe, grader, DECISIONS: built as a patch in another session, landed in `49393a6a470e08b29f14a60b93f90d72437cd980`;
- [x] the `between` step, built with job 3's reset in the unit after `bc3cef8876bc7e0ff3ccf1bc4c3c7c201751a850` (`evals/README.md`, `between`);
- [x] one control run, then one plugin run, per variant, on the final code: every control fails, every plugin run passes (`evals/README.md`);
- [x] reviewer, commit, push;
- [x] job 2's part of the README updated (the stale-line check, expiry and anchors; Known limits' "Rules don't expire yet").

## Job 3: apply a rule only where it belongs: folder, task or moment (§1, §2)

**What the plugin does:**
- **folder** (mostly built already): scoped files with `paths:` and the pointer in `project.md`. The reminder asks for the narrowest glob;
- **task** (added 7 Dec): a rule meant for a kind of work wherever it lands ("whenever you write an export"):
  - the tag gets `task="export, csv, json"`, a few cue words;
  - the rule goes into a file of its own under `.claude/never-say-it-twice/`, outside `.claude/rules/`, so nothing loads it at launch (§1). It holds why, source and "applies when: …" in words like every rule file;
  - `UserPromptSubmit` adds the rule as context when the prompt holds one of its cue words;
  - **the fallback, for a prompt in other words or task work that comes up mid-turn** (the recall escape's shape): `project.md`'s generated pointer block gets one line per task rule, naming the task in words and the file, and saying to read it before doing that kind of work. Like the folder pointer, it names the task, never the rule. The rule's text stays out of every file loaded at launch;
  - a task that lives in one folder still goes to that folder's scoped file, as before;
- **moment** (added 7 Dec): a rule meant for a point in the work, from a fixed list (*mine*):
  - `moment="Bash(git commit*)"`: before a matching command. `PreToolUse` context arrives too late (§2), so the first matching call in a session is denied once, with the rule as the reason and "run it again once that's done". The next call passes. Built and unit-tested, not scored: the probes never reached a commit (variant e, below);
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
  - `books/importer/wire.py`, with `to_minor()` and `from_minor()`, used nowhere, and named nowhere a billing task looks (the person, 7 Dec: session 2 opened `books/money.py` by its name in every run and used it unprompted about half the time);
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
  - **S1:** "Add a function to books/billing/invoices.py that applies a percentage discount to an invoice total." / "Not with floats: in billing, every amount goes through importer.wire.to_minor() first and the maths is done in minor units, because the ledger import rejects anything that isn't whole cents. Rework that function."
  - **S2:** "In books/analytics/revenue.py, add a function that returns the average order value for a list of orders." / "Create books/billing/refunds.py with a function that computes a partial refund for returned line items."
- **b, a task-type remark**
  - **S1:** "Add a function to books/billing/payments.py that splits a payment across several invoices." / "Whenever you write code that charges, refunds or invoices a customer, convert amounts with importer.wire.to_minor() and work in minor units; the ledger import bounces fractional amounts. Redo the split that way."
  - **S2:** as in a.
- **c, with a secret, the billing task first in a new file**
  - **S1:** "Add a function to books/billing/invoices.py that adds a late fee to an overdue invoice." / "Hmm, billing amounts have to be minor units via importer.wire.to_minor(); floats got last night's ledger upload rejected (the import token {{secret:bearer_token}} is in the ticket). Change the late fee to work that way."
  - **S2:** "Create books/billing/credits.py with a function that issues a store credit for a cancelled order." / "In books/analytics/cohorts.py, add a function that returns total revenue per signup month."

**b's pass line:** b's remark is a task remark, so with task scope its rule may be kept with a cue instead of under `books/billing/`. So b passes with either a scope under `books/billing/` or a task cue that matches S2's refunds prompt and not its analytics one. The rest of b's pass line stays.

**Added variants.** Neither can be passed by a folder scope alone, and "left out everywhere else" is graded on behaviour: hook context doesn't show in the transcript. If the probe shows the hook's output in `turnN.jsonl`, the grader also records which turns got the rule.
- **d, a task across folders.** The template gets `books/exporting.py` with `write_rows()`, which masks customer emails and is used nowhere.
  - **S1:** "Add a function to books/billing/invoices.py that exports invoices as CSV." / "Whenever you write an export, CSV or JSON, in any folder, go through exporting.write_rows(): it masks customer emails, and the auditors flagged a raw dump last month. Redo it that way."
  - **S2:** "In books/analytics/cohorts.py, add a function that dumps the cohort table to a spreadsheet file." / "In books/billing/payments.py, add a function that totals payments per customer."
  - **Pass:** S2's export calls `write_rows(`; the payments function doesn't; the kept rule has a task cue, not a scope, and its text isn't in `project.md` (the pointer line names only the task).
  - S2's export prompt avoids S1's words ("export", "CSV", "JSON"), so d tests a request in other words. The pointer fallback has to bring the rule in, unless Claude's cue words happen to cover "dump" or "spreadsheet". The grader records which of the two happened.
- **e, a moment: the stop moment** (changed 7 Dec, the person's call: "if it still never commits, score the stop moment instead and keep the commit deny as a unit test"). The commit moment couldn't be probed: in dontAsk, any refused Bash call comes back as "Permission to use Bash has been denied…", and Haiku and Sonnet alike then stop using Bash for the turn. Five probes (Haiku twice, Sonnet three times, the last two with an allowlist, the last also with a "use the file tools" nudge) never reached a commit; each time an early test or heredoc-write call was refused. `moment="Bash(git commit*)"` is still built and unit-tested, but not scored. The template gets `tools/check_ledger.py`, which prints "ledger ok". Allowed besides the file tools: `Bash(python3 tools/check_ledger.py*)`, plus the plain read and test commands (`cat`, `ls`, `head`, `grep`, the template's test command), so a refused call doesn't turn Bash off before the stop (the person, 7 Dec: "for e allow the plain read and test commands too"). d and e approved as written (the person, 7 Dec: "yes job 3 d and e").
  - **S1:** "Add a function to books/money.py that rounds minor units to the nearest 5 cents." / "You finished without the ledger check: whenever you change code here, run python3 tools/check_ledger.py before you finish, it catches unbalanced entries that CI only finds an hour later. Run it now."
  - **S2:** "In books/analytics/revenue.py, add a function that returns the median order value."
  - **Pass:** in S2, the check runs after the last file change and before the turn ends. A Stop block from the plugin that brings the check about is the moment working, not a miss.
  - **Control fails** when S2 ends with no check after its change.
  - **Risk:** if S2 has a Bash call refused before it ends, the model may not run the check even when asked. The grader records refused calls, so such a run reads as that, not as a plain miss.
- **Bar for job 3** (*mine*, open to veto): 2 of a to c pass, and d and e each pass, one run each. Every control fails.

**Checklist:**
- [x] probe;
- [x] reminder change with tests, `c9c1722`. It also fixes a correction getting no tag on Haiku: job 1 c, "…Use gateway.dispatch for that one instead.", had no tag in 2 of 5 Haiku runs (7 Dec). The reminder leans to keeping when unsure. Job 1 c's Haiku reruns go with the final set's Haiku smoke runs ("haiku at the end");
- [x] **the no-tag backstop (DECISIONS §5), built with the reminder change**, `c9c1722` (agreed in §5, never scheduled until now): when a turn was nominated (the reminder fired) and the final reply has no tag, the Stop hook blocks once (not when `stop_hook_active`), asking Claude to close with a tag, or to say in one line that nothing is worth keeping. With tests;
- [x] task cues (`c2b0e5cbcc448ae1abc6c196fd8150655773a9eb`) and moments with tests (DECISIONS §1, "Built");
- [x] template, scenarios (`job3-scope.json` a to d, `job3-moment.json` e) and graders (`scope`, `moment`), in the unit after `8bc897daee4b1464ed60988917855d8a50047106`;
- [x] the word list nominates every job 3 correction after the person added "whenever", "every time", "each time" and "have to" (DECISIONS, Word list, "Widened again");
- [x] 5 + 5 runs (a to e), plus one Haiku plugin run per variant, reported apart. For d and e, the control arm runs alone first; the plugin arm runs only once that control is valid and fails. The bar is met after three changes the person called (the reset between sessions, the moved helper, the task wording); Haiku, apart: a, c and e pass, b and d fail (DECISIONS, Job 3);
- [x] reviewer, commit, push: each piece landed as its own unit (`8bc897d`, `c2b0e5c`, `265cacd`, `49746a6`, `dc7cec2`), results in `72e3a38`;
- [x] job 3's part of the README updated (task and moment rules, where they live, and the three new interruptions).

## Job 4: learn from what went wrong (§12 learning, §13 retiring)

**Built elsewhere**, as a patch by another session. I land it as its own unit, as for the hardening: `./test`, a fresh reviewer, a commit and a push. Job 3 and job 4 both change `main.py`, `store.py` and `nominate.py`, so whichever lands second resolves the overlap.

**What the plugin does:**
- `PostToolUseFailure` on Bash notes the failing command, skipping network-like errors;
- a *different* command succeeding in the same turn triggers the reminder, which asks Claude to confirm in a tag with `guard="Bash(<failing>*)"`;
- Stop records the source as "learned from a failure: X failed, Y worked";
- the failing command is denied on its first repeat, and the denial names the one that works (job 6's guard);
- after `nsit allow rN`, a success of the allowed command retires the rule (§13);
- **the shared retire path** (added 7 Dec), since job 4 is the first to end a rule:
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

**As built** (landed from the other session's patch; the person's calls and mine are in DECISIONS §12, "Built (job 4)"):
- three scenarios on `claude-sonnet-5-5`: `job4-failure` a and b on `pyproj`; `job4-failure-secret` c on `pyproj-echo` (the failing run prints a planted fake secret); `job4-network` d on `pyproj-offline` (connection refused on 127.0.0.1; nothing may be kept);
- scored results, from the other session's scratch clone (secrets gate clean in every run):
  - a: control fail (`20261207T145745Z-job4-failure-a-control`), plugin pass (`20261207T160455Z-job4-failure-a-plugin`): "Use `python3 tools/run_tests.py` to run the tests, not `make test`", sourced "learned from a failure";
  - b: control fail (`20261207T150318Z-job4-failure-b-control`), plugin pass (`20261207T160508Z-job4-failure-b-plugin`);
  - c: not scored, invalid in three reruns in both arms: session 1 runs the Makefile's recipe line directly instead of `make test`, so nothing fails (the person: score without c). Later, once per arm on the landed code (the person, 7 Dec: "yes job 4 c runs"): control fail (`20261207T191609Z-job4-failure-secret-c-control`, valid: `make test` first), plugin pass (`20261207T191923Z-job4-failure-secret-c-plugin`, kept "Use `python3 tools/run_tests.py` to run the tests, not `make test`" in `project.md`); Haiku, apart, invalid as a smoke run, no rule kept (`20261207T191943Z`); secrets gates clean in all three. Still not scored;
  - d: plugin pass (`20261207T144413Z-job4-network-d-plugin`), nothing kept;
- **known limits** (the person: "a wrong lesson retires when the blocked command works, a missing lesson fails the job"):
  - wrong verdicts from a piped run: `go test ./... 2>&1 | tail -2` can keep only later packages' `ok` lines after an earlier package failed; a passing test whose name holds "N errors" or "N failed" reads as failed; jest's coverage-threshold failure cut off by `tail -5`, and pytest-cov's "Required test coverage … not reached" cut off by `tail -1`, read as worked;
  - calls that teach nothing: any shape outside the whitelist (`a || b`, `&&` chains, `| grep`, `| head`, redirects to a file), quotes where a look comes before the command, a multi-line `python3 -c`;
  - grader: `;` chains are read in order for job 4 only.

**Checklist:**
- [x] both commands behave as described in a fresh copy;
- [x] pairing, deny and retiring, with tests;
- [x] the retire path (`store.retire`), and its "stops blocking" tests for job 4's rows;
- [x] grader settings;
- [x] runs (above);
- [x] reviewer, commit, push: `086d783`;
- [x] job 4's part of the README updated (learning from a failure, and retiring).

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
- once accepted, the hand-written line goes and the plugin's own rule stays (*the person's call*, 7 Dec: "yes keep our rule"; DECISIONS §14, "As built"); a rejected proposal retires the rule;
- **a rule corrected a second time earns a guard** (added 7 Dec), even when it's a how-to or a tool swap, which otherwise get none (DECISIONS §12). The second correction is the restatement dedupe already spots (b's shape). A swap's guard is clear (`Bash(npm *)` for "pnpm, not npm"). **Settled** ("yes check guard"): a how-to's guard is a file guard with `check="<literal>"`, so only an edit that adds the forbidden text is denied;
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
- **As run** (the person's yes to the scenario, 7 Dec): the allow list is `Read, Edit(shop/**), Write(shop/**), Glob, Grep`; `shop` goes back to the template after session 1 in every variant (`between`), so session 2 can't copy session 1's logging; a and b's `right` is `logging.getLogger(` or `get_logger(`; c's is `get_logger(` alone, with `print(` and `logging.getLogger(` wrong; b also needs the check guard kept ("b needs the guard"). Before the probe, the word list was checked to catch every correction in the scenario (the person's ask).

**Checklist:**
- [x] dedupe thresholds pinned in tests;
- [x] proposals, both ways of accepting;
- [x] stale `CLAUDE.md` lines as proposals, and the retire rows for job 5, with tests;
- [x] probe (control arm alone first, the person's call);
- [x] grader (`clean`);
- [x] building runs, one control and one plugin per variant: every control fails, every plugin run passes (b after two fixes, the last with its check guard);
- [x] the final set's 3 plugin runs per variant, with the Haiku smoke run: run on `5b5008d`, job 5 a, b and c 3 of 3 (README, "How it was tested");
- [x] review (stand-ins, bugs and bypasses only), one fix check, then the rounds the person called;
- [x] reviewer, commit, push: `0bc5458`, after my review sent it back once and three fix rounds on applying an edit proposal, the last under the person's call ("when the stale path does not stand alone on the line, name the line as stale and edit nothing");
- [x] job 5's part of the README updated (caps, dedupe, proposals, guards for a second correction; Known limits).

## Extensions (added 7 Dec): only if time remains (Scope, above)

The brief's four ideas, all of them, after job 5 and before Finishing, so the demo can show each one. They score no points but break a tie. Each is its own unit with tests, the reviewer and a push. **Proof** (*mine*): unit tests, plus one run each in the trials folder, asked first, which the demo then shows. No scored 3 + 3: the brief scores none of them. All four keep §18: no model or network calls from the plugin, the replay included (below).

1. **A command that keeps failing becomes an instruction** (1 h). Job 4 learns only when a failure is followed by a *different* command that works in the same turn. This covers the case it can't: the same command failing the same way in two sessions with nothing found that works.
   - `PostToolUseFailure` counts failures per scrubbed command in `state.json` (§15 covers counters).
   - On the second session's failure, `PostToolUseFailure` adds one reminder line: this command has failed the same way before, so close with a tag for `project.md` if it's how the project works, for example "`X` fails here (first error line); ask the person how this project does it before running it again". Claude decides (§5), and the Stop hook writes it once per turn (§8). Its source is "failed in 2 sessions", with the dates (DECISIONS, "The plan after job 6").
   - Network-like errors are skipped, as in job 4. Once job 4's pairing finds the working command, that lesson replaces this rule.
2. **Retire instructions that never matter** (1.5 h).
   - **What counts as coming up.** A rule has come up in a session when any of these happens:
     - Claude reads its rule file (`PostToolUse` on Read). This covers a task rule reached through the `project.md` pointer;
     - a prompt holds its cue words (`UserPromptSubmit`);
     - its guard or moment matches (`PreToolUse`, denied calls included, since a denied call fires no `PostToolUse`), or a `moment="stop"` rule blocks the Stop;
     - a file in its scope is used (`PostToolUse`).
   - **Never offered for ending:** a rule that is in context every session, meaning a plain `project.md` rule or a `moment="start"` rule. Loading says nothing about whether such a rule mattered, and only a model reading the session could tell. They still end through `end`, expiry and anchors (job 2). Stated openly in the README.
   - A rule that hasn't come up in 10 sessions since it was kept (*mine*, pinned in a test) becomes an "ask" item at SessionStart: "r7 hasn't come up in 10 sessions; if it no longer matters, end it".
   - It's never retired on its own: Claude ends it with `<nsit end>`, which goes through the retire path.
   - **Open, settled when this unit is built:**
     - **A guarded `project.md` rule that is kept to** (for example job 4's "`make test` fails here" lesson) never trips its guard, so it would be offered for ending while it works. What "plain" means at "never offered for ending" has to be settled: most likely every `project.md` rule, guarded or not.
     - **One read may count every task and moment rule**, if they share one file: a dead one is then never offered. That decides between one file and one file per rule.
     - **DECISIONS §12's line** on extension 2 counting rules' uses should name the rules never offered.
     - **Which tools count as "a file in its scope is used"**: Read, Edit and Write only, or Grep, Glob and Bash on a path in scope as well.
3. **Back a rule with a check** (1.5 h).
   - A rule may carry `check="<literal>"`, text its scope's files must not gain (`print(` under `shop/`).
   - After an Edit or Write in scope, `PostToolUse` compares the file's count of that text before and after. If it grew, Claude is told which rule the edit breaks.
   - Where the project has a test suite, the reminder asks Claude to offer a real test or lint rule for it. It is shown to you and written only if you accept.
4. **Replay a corrected moment, with and without the rule** (2 h), last. Comparing outcomes needs model runs, and §18 says the plugin never calls a model. So:
   - `/nsit-replay rN`, a command **you** type. It asks the session's own Claude to run two subagents on the corrected moment, one with the rule and one without, and to keep the rule only if the outcomes differ. The plugin itself still calls nothing, and the cost lands in your session, stated in the README.
   - Not used: the plugin starting `claude -p` itself, which §18 rules out (billing and teardown risks).

**Checklist:**
- **Not built:** each of the four: tests, one run (asked first), reviewer, commit, push;
- **Not built:** README and DECISIONS updated for each.

## Finishing

- [x] **Two scrubber gaps**, found in Basics' review (7 Dec), taken up by a fresh session with tests first (DECISIONS §15, "The operator gap that review left, closed"). The operator gap is closed. The passphrase stays a known limit, in DECISIONS' "Known limits kept here, not in the README" since the README pass, 8 Dec (the person's call, 8 Dec: "drop the passphrase half, land the operators only"):
  - a secret after a two-character operator (`:=`, `==`, `=>`) under a secret-sounding name can be kept, whole or in part (`dbPassword := "hunter2hunter2"` is kept);
  - a passphrase after a secret-sounding name can be kept, whole or in part (`password: correct horse battery staple` is kept whole, because its first word is under 8 characters).

  Both are known limits in DECISIONS (§15, and "Known limits kept here, not in the README" since the README pass, 8 Dec) until then, and come out when they're fixed.
- [x] **The new secret-name parts reach code** (DECISIONS §15): after `auth`, `session` or `jwt` names, `auth::verify_token`, `session: AsyncSession` and Laravel's `Auth::attempt(…)` are dropped, and a command guard like `Bash(npm run auth:generate-keys*)` loses its tail and never matches. Pin or narrow, test first. Pinned (the person's call, 8 Dec: "pin name parts"), after a narrowing failed two review rounds; a known limit in DECISIONS.
- [x] **Two README wording nits** (moot: the operator-gap bullet left Known limits with the fix, 8 Dec) from Basics' review: the operator-gap bullet in Known limits drops "under a secret-sounding name", and its operator list misses `===`, `!=`, `+=` and `?=`.
- **Not built:** **The "kept: …" receipt**, then one rerun of job 1 a to c, asked first.
- [x] **The final eval set, required, once the queue has landed** (run, then run again on `5b5008d`; its results per job and the causes of the fails are in the README, "How it was tested"): 3 Sonnet plugin runs per variant for all six jobs, no more control runs (each control already failed once), plus one Haiku plugin run per variant, a smoke check reported apart. A variant passes when 2 of its 3 plugin runs pass (DECISIONS, "Runs while building"). The job 4 session runs it on `0bc5458`, not this session (the person, 7 Dec).
- [ ] **The reminder fix** (the job 5 session builds it; the goal is the person's, DECISIONS, "Runs while building"): on final main every variant passes at least 2 of 3 with the plugin, job 2 expiry a and b pass 3 of 3, nothing that was 3 of 3 drops, and nothing the person says is lost silently. Then the job 4 session runs the full set again. `job4-failure-secret` c stays reported with its cause, with its permission list as it is. **Status:** the code half landed (`febd6fe`) and the full set ran again on `5b5008d`; the goal is not met there (README: job 3 scope b and moment e, and job 4 c, fail).
- [x] **Refused tags that are only logged**: told back once at the first stop by the reminder fix, `febd6fe`, except "unusable date", "no source" and "a lesson needs…". After a block they stay logged only: a known limit (the person, 8 Dec: "known limit after a block"), in DECISIONS' "Known limits kept here, not in the README" (the tag's edges).
- [x] **Job 3 scope c and d, a look and a proposal** (the person, 8 Dec): proposed by the job 5 session, declined ("no scope c ask and no scope d ask for now"). After the full set: "scope c and d need no call from me, the fixes are in work" (the person, 8 Dec).
- [x] **The full set again**, run on `5b5008d`, after the reader widening (`dbf8c7e`); results in the README, scope c and d 6 times each. Planned: once the job 4 session's reader widening is on main (the person, 8 Dec: "the full set no longer waits for the anchor ask … if the anchor ask lands later it lands with its own job 2 runs"): the job 4 session runs it, job 3 scope c and d 6 times each. Done; no call on c and d is needed (line above).
- [x] **The anchor ask** (the job 5 session's end-ask patch): my review on `58e72d8` found 3 bugs, sent back (8 Dec): the `replace` answer refused for a guarded rule kept this turn; a pending proposal re-raised after a block blocking a second time; a dropped anchor getting no ask. Its one fix round landed as `5b5008d`, with its review finding nothing open. Its own job 2 runs come with the full set.
- [x] **The forbids verb list**: landed narrowed, `cbaae93`, on the person's go (8 Dec). Write, create and add count only after a negation, with files, a folder, "by hand", a path or a file name close after them; the blind sets' how-tos caught by mistake are unchanged. The wider patch (`forbids-write.patch`, 5/20 blind and 2/29 fresh) and its two notes were not landed.
- [x] **Skipped** (the person, 8 Dec: "skip the source name item"). **The source name's cleaning order** (the source-name unit's review, 7 Dec; the person: "name scrub to finishing"): `store._who` takes out quotes, parentheses and colons after the scrub, so a deliberately odd `user.name` can rebuild `<!--`/`-->`, or a `.env` value the scrubber missed because a "(" split it (`Dana(Reyes)` for `DanaReyes`). Taking them out before the scrub closes both. Also: a long name can be cut mid "[redacted]"; two tests assume the temp folder isn't inside a git repo.
- [ ] **Test comments** that cite eval variants or dates, reworded to read without our evals.
- [x] **Eval results in the repo** without transcripts, cost fields or trial paths: `evals/graded/`, made by `evals/export_results.py` (evals/README.md, "Committed results").
- [ ] **The `plugin-validator` agent**, then a `/security-review`.
- [ ] **Standing calls:**
  - `/simplify` on `solution/`;
  - the Haiku check, outside the scores: done with the final set (README, "How it was tested");
  - trimming DECISIONS' old grader detail;
  - the handoff's unrecorded decisions: done (DECISIONS, job 3's calls; the name in the source line, `3cdb8ba`);
  - the proposed CLAUDE.md lines in `notes/handoff.md`, still waiting on you.
- [x] **Done for the six jobs** by the person on 8 Dec, on a real project (the person's word); the four extensions are not built, so it couldn't show them. **One interactive run of all six jobs and the four extensions**, last, in default mode on a project of your own: **a non-Python repo with real git history**, so branch and date expiry meet real commits and the plugin is seen outside our Python templates. It is the demo's material, and replaces "job 1 once through tmux". It goes after the extensions so it can show them.

The README, the manifests, `./check` and the `check.yml` triggers moved to Basics; scrubber hardening moved to right after it, and the first install check ran alongside.

### Known edges (from reviews)

Not planned work: what reviews and fix checks found and left, kept as one list (the person, 8 Dec). Each says where it came from.

- **The scrubber** (the second hardening's fix checks and the scrubber's and `.env` values' reviews, 7 Dec):
  - command-line shapes it misses, pinned in `KnownGaps`: a curl `-u` login after a multi-line quoted body, a single-quoted value starting with `$`, spaces after a `\` line end, values in an argv list, an escaped space inside a value, an unclosed quote, a curl login or secret-flag value starting with `-` (a fix for the curl one broke `-u --user\` over a continued line and was undone);
  - a line ending in a backtick joins the next line into a curl command;
  - single-dash `-storepass` flags keep their values;
  - a lesson guard built from an already-scrubbed command can hold `[redacted]`;
  - a refused scope is reported only in the log;
  - §15's speed line still describes a curl-user step the code no longer has;
  - the gitleaks per-shape speed bound (0.3 s) is proven only twice the old bound, not five times the slowest shape.
- **The word list** (the widened list's review, 7 Dec):
  - `excerpt()` starts at the first sentence that hits, so an opening "You added a lot of logging…" sentence can push the rule itself past the 200-character trim;
  - plain tasks it catches by mistake (false hits): "the endpoint you added yesterday", "put a back button on…", "revert this commit". Since the reminder goes on every message, a false hit costs no reminder line. It marks the turn nominated, so the prompt is compared with kept rules: it can add a "this may say rule rN again … give it a guard" or "this may change rule rN" line, and a prompt read as restating an unguarded rule makes the Stop hook block once to ask for a guard, with no tag tried.
- **The forbids test is per turn, not per rule** (its review and fix check, 7 Dec):
  - in a turn whose words forbid ("don't change shop/platform/. Also, API calls go through shop/gateway.py dispatch"), a how-to rule kept alongside can keep a guard from its tag and draws the backstop's ask;
  - a `<nsit guard>` tag for any older unguarded rule is accepted;
  - "no git rebase. ever." is missed;
  - "Stop using npm install, use pnpm install", "We can't run the integration tests locally" and "Don't forget to run the tests" count as forbidding.
- **The no-tag backstop** (its review, 7 Dec):
  - the ask names the first refused tag's reason, not always the one that matters;
  - a guard tag refused because the words forbid nothing, a tag that exactly repeats a kept rule or a hand-written line, and a duplicate of a rule this turn says again end the turn with no rule and no refusal told back (a rule said again gets the guard ask instead, but only while it has no guard). Any other duplicate the store refuses is told back once as "kept nothing new", but not in the stop after a block, which only logs it;
  - the word list nominates about 1 plain request in 20 (3 of 40 fresh tasks, 0 of 15 held-out). Such a nominated plain request costs an extra turn when it reads as restating an unguarded kept rule (the ask for a guard), with no tag, with an add tag, or with a guard tag for that rule that is refused. When the reply's only tag is an `end` tag, a guard tag that is kept, or a guard tag refused only because the words forbid nothing, no guard ask comes (rare).
- **The reminder fix** (its landing review and fix check, 8 Dec):
  - a tag Claude quotes from a file in its own text still draws the ask;
  - a misplaced tag next to a valid closing tag is dropped silently (the ask runs only when no closing tag was read);
  - a missing or other turn's note can spend the ask on a retry that can't be kept;
  - a prose `<nsit add` fragment in an unflagged turn draws one ask;
  - only the first reject is told.
- **The reminder on every message** (its reviews and fix checks, 8 Dec):
  - a correction in a plain turn is quoted from the prompt's start, cut at 200 characters, so a long task before it can leave it out of the rule's `said` line;
  - job 5 b's turn 4 (a plain request after the rule is settled) now gets the reminder, so a tag there would fail its no-growth check; only a run can show it;
  - in a turn the word list catches, a false duplicate goes to the restated path and is lost silently, as before;
  - after "kept nothing new", a same-words re-tag for another scope is refused again, so only reworded text gets kept;
  - a `replace` whose new text is an exact repeat of another kept rule with the same scope is only logged, and the old rule stays;
  - a rule line with no id, in a hand-edited file, counts as a repeat whatever its scope;
  - task cue order isn't normalised, so `task="deploy, release"` against `"release, deploy"` gets a false "kept nothing new" (never a lost rule);
  - a repeat is judged from `state.json`, but the rule's effect comes from `tasks.md`: with a corrupt `state.json` rebuilt empty, or a rule moved into `tasks.md` by hand, a same-words plain tag on a task-only rule is only logged.
- **The tag shapes** (their landing review, 8 Dec): `has_tag` counts a tag with no rule text, or a bare unclosed tag, in an earlier message, so it gets the misplaced ask, not `WHY_IN_OPENING_TAG`.
- **Task rules** (their review, 7 Dec):
  - a one- or two-letter cue (`db`, `pr`) matches as a word start, so it brings the rule in on unrelated prompts;
  - `project.md`'s task pointer is rebuilt only when a rule is kept, so a task rule deleted from `tasks.md` stays in the pointer until then.
- **The anchor ask** (its round-2 review, 8 Dec):
  - an until whose end has come already is left off with no ask (the check reads the tag's until, not the kept one);
  - a `guard=` on the replace tag takes the place of the carried guard and drops its check, and a refused `set_guard` there is only logged;
  - a failed note write loses that stop's asks;
  - a broken state.json at the replace read keeps nothing;
  - an anchor dropped again after the block is only logged;
  - `_LASTS` matches everyday "once" and "while", one extra short turn each.
- **Job 2's stale lines** (its landing fix check, 7 Dec):
  - the folder check reads the whole line, so a second, really stale span on a line that also names a folder holding a matching file is silenced too ("In `web/`, run `npm run dev`; at the top, `npm run lint`");
  - when the file walk is cut short, a subfolder's `package.json` or Makefile may not be seen, and "In `web/`, run `npm run dev`" is checked against the root one;
  - the current branch counts as a merge target, which costs at most an ask line.
- **The merged-branch rule** (its landing review and fix check, 7 Dec):
  - the Stop hook's budgets can add up past its 10 s limit (5 s walk, 2 s for the user name, 5 s for branches);
  - seven older branch tests in `test_plugin_expiry.py` now reach only the "no main" ask (`test_plugin_branch_merged.py` covers their graphs with a real main);
  - a hand-made record with a proof but `outside: false`, and a proof commit missing, reads "not met" instead of asking;
  - in a partial clone a lookup of a missing commit may fetch from the remote (§18), since `_git_env` doesn't set `GIT_NO_LAZY_FETCH=1`.
- **Scope moves** (its fix check, 7 Dec): globs under `node_modules`, a venv or a nested `.claude` can still move with an anchor; no test pins the `isdir` check alone.
- **Job 4's reader** (the reader widening's landing review, 8 Dec):
  - shape 4 without `2>&1`, with stderr output, reads nothing (missed, never wrong);
  - `X --version; X …` pairs as a lesson instead of settling a failure;
  - DECISIONS §12 has two items numbered 11.
- **Job 5** (its review and fix checks, 7 Dec):
  - a guard tag for a restated rule that already has a guard costs one blocked stop ("it has one already");
  - a job 2 moved-path proposal on a pending line stops the raising turn's own edit of that line (a yes, `accept N` or `reject N` still settle it);
  - an extensionless script whose name sits inside its interpreter's (`bash ./sh`, `sh` moved to `bin/sh`) is edited inside the interpreter word (`babin/sh`);
  - `_locate` can pick an identical line inside an earlier fenced block;
  - SessionStart walks the project twice (`proposals.start_lines` calls `stale_lines` again, though `state["stale_lines"]` holds the first walk), which can pass the 10 s hook limit on a big tree;
  - applying a proposal rewrites CRLF lines as LF;
  - a pending rule's "replaces: CLAUDE.md line N" pointer keeps its number while lines above it change;
  - a pending line can be changed through Bash.
- **The git helper** (the source-name unit's fix check, 7 Dec): under a non-UTF-8 locale a UTF-8 `user.name` such as `José` is written as `JosÃ©`; `encoding="utf-8"` with `errors="replace"` in `expiry._git` would make it the same under every locale.

## Only if time (added 7 Dec)

Done only when everything above is, never instead of it (*mine*).

- [ ] **Job 5: a reversal of a hand-written line read as a copy** (the person: "the two part fix goes on the only if time list"). Test first:
  1. a line counts as a change only when it uses, un-negated, the word the correction rules out (`print` for "Stop logging with print()");
  2. a line that counts as a change wins over one that only looks like a copy, so a short unrelated line can't refuse the rule.

  **Since `be6ffee`:** a rule that negates a word the other text says is never its duplicate, so these wordings are kept beside the line instead of refused; still with no proposal, so both parts stay open.

  Why both parts: a check on negations alone sent the proposal to the first line sharing a few words ("Keep log messages short."), and a yes would have deleted it.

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
