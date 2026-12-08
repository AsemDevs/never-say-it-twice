# Handoff

Written 2026-12-08T133213Z, on top of a6ab55b95926fa79aebded51eebf018ef13aafc1.
The person asked for a `/checkpoint` before clearing the landing session ("slice 3"), after a long run of landings on 8 Dec.

## Where we are

- **All six jobs are built** in `solution/`, with unit tests (`./test`) and evals. Not built: the four extensions and the "kept: …" receipt (DECISIONS.md, line 3).
- **The final eval set** ran on `5b5008d`. Its results per job, with the cause of each fail, are in the README ("How it was tested"). Later fixes landed with unit tests; job 4's grader change regraded c's runs (DECISIONS, job 4 calls 14–16). The newest result folders in `evals/results/` are from 7 Dec; the final set's runs live in the shared trials folder.
- **The person's interactive run** is done (8 Dec).
- **Known limits:** the README's Known limits section; three final-set runs stay known limits (the person, 8 Dec): job 3 scope d runs 3 and 6, job 2 expiry c run 1. Also kept (the person, 8 Dec): job 4's chained `; … | tail` reading ("keep chained tail"); job 4 secret c parked.
- **Finishing** (`notes/spec.md`): the open boxes there.

## Done since the last checkpoint, with proof

Every commit below passed `./test`, its review (nothing open) and CI (`ci` and `check`):

- `be6ffee` stale-line proposal only when the kept rule covers every code file; `8830c41` a partly stale line is kept, a moved file is found among same-named ones.
- `70165b5` the no-tag Stop ask fires only when a tag was tried and not kept.
- `bb4a9c4` handoff rewrite; `365c975` spec boxes ticked.
- `01db7de` the project walk's only limit is its time budget; folder names may hold single spaces.
- `acaa4e9` job 4 reads a command run after `set -a; . .env; set +a;`.
- `38f96bb`, `e837a88` two `reviewer.md` lines (shell-reading code; parsers that accept more shapes), both escape answers approved by the person.
- `f2d2234` no `<nsit` tag goes unseen (kept or told back once).
- `a6ab55b` job 4 grading: the deciding call settles the run; a plugin run whose only working call the permission list refused is invalid.
- Dropped on the person's bar "nothing main denies today may pass": shell-block, then plain-cat (its last round still let `cat …; git diff --output=<rule file>` through).

## Open

- **Spoken secrets** (job 5 session, round 1, sha 05f6079a…): not landed. Its review found two items that are neither fixed nor listed: after "password", a one-word value read as prose is kept (`the password is butterfly`, `ADMIN`, `the db password is secret`, `flying purple dishwasher`); and "Set the password to expire every 90 days" / "change the password to use argon2" are cut. Both fix rounds are used: **the person decides** "third round spoken secrets" or "list them as known limits".
- **Guard forms** (finishing session, approved "yes guard forms"): back for round 1 after 2 bugs: an absolute path into the project (`Edit(/home/u/proj/vendor/**)`) kept as a guard that matches nothing (main refused and asked); lists joined by `;`/`and`/`|`/`or` or naming Glob/Grep/WebFetch kept as one dead pattern. Its "two known limits in the README" aren't written anywhere yet. **Round 2 arrived after this checkpoint:** `guard-forms/guard-forms-r2-on-a6ab55b.patch` in the shared trials folder, sha256 1e63150e…, on `a6ab55b`; it claims both bugs fixed and the limits in DECISIONS. Give it a fix check; the finishing session asks that anything more found goes to it (its person decides), not straight back for a round.
- **README pass** (job 5 session): lands last, rebased once on final main.
- **Review notes for a docs unit:** DECISIONS lines ~488–489, a sentence from the walk unit sits under the wrong bullet; `_LOOK` counts any `git diff/log/show/grep` as a look, so `git diff --output=<rule file>` passes the own-files guard on main.
- **How landing works now** (the person, 8 Dec): reviews may run side by side as general-purpose stand-ins, each in its own clone under the shared trials folder's `review-clones/`; the one real `reviewer` runs in this checkout at landing and checks what the rebase touched (a conflict means a full review). Peer sessions review only in their own clones with general agents, never `reviewer` (their reviewer's mark lands in this checkout's git folder and blocks the stamp), and run `./test` only in their clones.
- **Proposed CLAUDE.md lines:**
  1. In the Commits bullet, after "commit at the end of each unit…": "A patch whose review finds nothing open lands without asking; tell the person after. Ask first only when it changes one of their calls or drops something the brief needs." (the person, 8 Dec)
  2. In the Commits bullet, after the reviewer line: "Reviews may run side by side as general-purpose stand-ins in separate clones; the one `reviewer` agent runs in this checkout at landing and rechecks only what a clean rebase touched; a conflict means a full review." (the person, 8 Dec)
  3. The nine proposed lines from 7 Dec, still waiting: `git show be6ffee:notes/handoff.md`, "Proposed CLAUDE.md lines".

## Decisions taken

- The person's 8 Dec calls behind the landed units are in DECISIONS (walk budget, spaces, stop ask, unseen tags, env reader, job 4 calls 14–16, keep chained tail).
- Not recorded in DECISIONS: shell-block and plain-cat dropped on "nothing main denies today may pass" (*agreed*); the parallel-review landing method (*agreed*, see the proposed lines).

## Next step

Wait for the person's spoken-secrets call and for guard forms round 1 from the finishing session; review and land them, then the README pass. First command: `git status --short`.
