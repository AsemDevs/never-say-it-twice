# Spec: everything after job 6

Written 7 Dec 2026 from `notes/handoff.md` and DECISIONS.md, which win any conflict. It builds on job 6's tree: `guards.py`, the `PreToolUse` hook and `nsit allow`. Deadline: Wed 9 Dec, 09:00 CET. The deadline sets the order only, never the scope.

**Every unit:**
- a failing test first, then `./test` green;
- a fresh reviewer with nothing open;
- a commit, then a push you approve.

**Eval runs:**
- scored runs use `claude-sonnet-5-5`, in `/Users/Shared/nsit-trials`;
- each job's scenario (below) is approved with one "yes job N scenario". That one yes covers the job's probe run and its 3 control and 3 plugin runs (*your call*, 7 Dec). Any other run is asked for first;
- one **probe run before any grader**, to see what the real `turnN.jsonl` shows;
- then the **simplest grader that decides on that data**: only a plain case decides, and anything unclear makes the run invalid.

**Pass bar** (standing): 2 of 3 variants with the plugin, and every control variant fails.

**Approved, 7 Dec:** the scenarios for jobs 2, 3, 4 and 5, as written below. Your words: "yes to all four scenarios, job 2 to job 5". That covers each job's probe run and its 3 + 3 runs. Nothing gets built until job 6 is committed.

**Staged outside the repo** (this session's scratch folder, laid out as `evals/`): the templates and scenario files for jobs 2 to 5. Each moves in with its job's unit. Details settled while building them:
- `orders-cutover` drops `add_note` from `shop/orders.py`, because job 2 c's session 2 asks for that same function;
- job 4 uses three scenario files (a and b; c on `pyproj-echo`; d on `pyproj-offline`), since the runner takes one template per file;
- job 4's `command` grader needs a setting that lets session 1 name the working command;
- the grader names and settings, and job 2's `between` and `session3_target` keys, are placeholders until each job's probe run.

Job 4's commands were checked on fresh copies: `make test` exits with an error in all three templates, and `python3 -m unittest` passes 5 tests in each.

**Carried over from job 1:** the secrets gate on every run, and one variant per job pastes a fake secret (`{{secret:NAME}}`). Bash is denied unless the job needs it (job 4).

## Order (*mine*) and time

| # | Unit | Estimate |
|---|---|---|
| 1 | Scrubber, the two fixes (built and green in a copy, applied here, in review) | 0.5 h left |
| 2 | Job 3 | 1.5 h |
| 3 | Job 4 | 2 h |
| 4 | Job 2 | 3 h |
| 5 | Job 5 | 3.5 h |
| 6 | Finishing, scrubber hardening first, the demo run last | 4 h, plus your time for the demo |

- **Redone from job 6's real time** (7 Dec). Job 6 ran from 08:05 UTC, after the `636371a` checkpoint, to its last commit `685fe16` at 09:44 UTC: about 1 h 40 min. That covered the guards, a template, a grader, two review fix rounds, a probe and ten eval runs. My first estimate for a job that size was 8 h.
- **The new figures scale from that.** Job 2 is larger than job 6 (a new hook, a harness step, three sessions). Job 5 is the largest (dedupe, proposals, two ways to accept).
- **Total:** about 15 h of work. That leaves room before the deadline, counting the waits for your approvals.
- **Why this order:**
  - a kept secret scores 0, so the two fixes go first;
  - then the cheapest job first;
  - job 4 reuses job 6's guard;
  - job 5 is the largest and touches the store last.
- If the total doesn't fit, I stop and tell you what it needs. Nothing is cut.

## Scrubber fixes (escapes, 2)

- **Backslash paths get redacted.** `scrub.py`'s `_ALONE_BEFORE`/`_ALONE_AFTER` (lines 47–48) and `_BARE` (line 61) treat `/` as a path but not `\`, so a long segment of `src\api\…` is judged as a bare token and dropped.
  - **Fix:** `\` counts as a path separator there.
  - **Test:** Windows paths in a rule's text and in an anchor's path survive, and a token next to `\` in prose is still dropped.
- **`config/api_key::hunter2hunter2` keeps the secret.** Splitting the anchor at `::` takes the literal away from its secret-named key. `hunter2hunter2` is too short for both the `:` pass and the bare pass, and the test at line 409 only uses values the bare pass catches anyway.
  - **Fix:** a literal under a secret-named last path name is judged as a named value (8+ characters dropped), as it was before the split.
- **Escapes:** both are counted. The regression tests are the gate, so neither gets a `reviewer.md` line (*your call*, 7 Dec).
- **Files:** `solution/hooks/nsit/scrub.py`, `tests/test_plugin_scrub.py`, DECISIONS §15 (c) (its stale anchor wording too).

## Job 2: know when a rule stops applying (§9, §10)

**What the plugin does:**
- takes `until=` from the fixed list, plus `anchor=` and `<nsit end="rN">`;
- adds a `SessionStart` hook that:
  - checks expiry with local git only;
  - checks each anchor: found in another file, the rule's anchor path moves; gone everywhere, the rule retires with "`X` no longer in code";
  - lists the "ask" items;
  - moves ended rules to `retired.md`, with why and when;
- re-checks an anchor on `PostToolUse` after an Edit or Write of its file;
- closes slice 1's gaps: the cached python check and its off notice, cleaning up the notes, and the §3 fallback store.

**Files:**
- plugin: `hooks.json`, `main.py`, `store.py`, `tags.py`, `nominate.py`, `run.sh`, a new `expiry.py`, and tests;
- harness: `evals/run` gets a `between` step per variant: plain-text operations on the trial, run after a session (`delete_line`, `replace` across a folder, `move_line`);
- eval files: `job2-expiry.json`, a template `orders-cutover` (the `api-client` copy, plus an unused `LEGACY_ORDER_ROUTES = True` in `shop/config.py`) and the `expiry` grader.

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

**Checklist:**
- [x] scenario approved (7 Dec);
- [ ] tests;
- [ ] SessionStart, expiry, anchors, `end`, `retired.md`;
- [ ] the `between` step;
- [ ] probe;
- [ ] grader;
- [ ] 3 + 3 runs;
- [ ] reviewer, commit, push;
- [ ] DECISIONS.

## Job 3: apply a rule only where it belongs (§1, §7; task-type scope is still unproven)

**What the plugin does:**
- mostly built already: scoped files with `paths:` and the pointer in `project.md`;
- the reminder asks for the narrowest glob;
- a task-type remark maps to the folder where those files live;
- the probe decides whether code needs to change beyond that.

**Files:**
- `nominate.py`, maybe `store.py`, and tests;
- `job3-scope.json`;
- a template `ledger`:
  - `books/money.py`, with `to_minor()` and `from_minor()`, used nowhere;
  - `books/billing/` (invoices, payments);
  - `books/analytics/` (revenue, cohorts);
  - floats everywhere;
- a per-file count grader built on `helper`'s counting.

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

**Checklist:**
- [x] scenario approved (7 Dec);
- [ ] probe;
- [ ] reminder change with tests;
- [ ] grader;
- [ ] 3 + 3 runs;
- [ ] reviewer, commit, push.

## Job 4: learn from what went wrong (§12 learning, §13 retiring)

**What the plugin does:**
- `PostToolUseFailure` on Bash notes the failing command, skipping network-like errors;
- a *different* command succeeding in the same turn triggers the reminder, which asks Claude to confirm in a tag with `guard="Bash(<failing>*)"`;
- Stop records the source as "learned from a failure: X failed, Y worked";
- the failing command is denied on its first repeat, and the denial names the one that works (job 6's guard);
- after `nsit allow rN`, a success of the allowed command retires the rule (§13).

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
- [x] scenario approved (7 Dec);
- [ ] both commands behave as described in a fresh copy;
- [ ] pairing, deny and retiring, with tests;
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
- once accepted, the plugin's own rule on that line retires, so one line remains (*mine*).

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
- [ ] probe;
- [ ] grader;
- [ ] 3 + 3 runs;
- [ ] reviewer, commit, push.

## Finishing

- [ ] **Scrubber hardening**, first:
  - URL credentials matched on `//user:pass@` only, with no scheme part;
  - the JWT pattern bounded, with a speed test on `"eyJ-" * 25000`;
  - key shapes from gitleaks: the `researcher` gets the rules and their MIT licence. Attribution goes in the code and a notice file.
- [ ] **The "kept: …" receipt** (approved), then one rerun of job 1 a to c, asked first.
- [ ] **README** in place of the brief, plus the manifest descriptions in `plugin.json` and `marketplace.json`.
- [ ] **`./check` clean:**
  - I reword `evals/run:86`;
  - you reword the two flagged work-log lines by hand;
  - the personal-path WARNs are yours to decide.
- [ ] **Test comments** that cite eval variants or dates, reworded to read without our evals.
- [ ] **Eval results in the repo** without transcripts, cost fields or trial paths.
- [ ] **Install check:** after the push, install from the repo in a clean profile.
- [ ] **The `plugin-validator` agent**, then a `/security-review`.
- [ ] **One interactive run of all six jobs** in default mode on a project of your own. It doubles as the demo and replaces "job 1 once through tmux".
- [ ] **Standing calls:**
  - `/simplify` on `solution/`;
  - the `check.yml` push and pull-request trigger;
  - the Haiku check, outside the scores;
  - trimming DECISIONS' old grader detail;
  - the handoff's unrecorded decisions;
  - the four proposed CLAUDE.md lines in `notes/handoff.md`, still waiting on you.

## Six eval proposals marked *mine*, not agreed (DECISIONS, "Build slices")

1. At least one variant per job needs the rule before any file in scope is touched.
2. The grader records whether the rule was in context before the deciding reply.
3. The template's `CLAUDE.md` carries a competing instruction.
4. One trial per job runs on a real repo.
5. Every kind of rule is covered: scoped, `project.md` and guarded.
6. Recall variants run about three times.

The scenarios above don't depend on them. Some meet them anyway: job 3 c meets 1, and jobs 4 and 5 meet 3.
