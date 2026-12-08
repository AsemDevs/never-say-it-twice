# Handoff

Written 2026-12-08T195251Z, on top of b30227ef721f867156987554200df02d21e4f276.
The person asked for a `/checkpoint` before clearing the landing session ("slice 3") after the evening's landings; the work-log handover entry `2026-12-08T194403Z-slice3-handover` has the same picture with more detail.

## Where we are

- **All six jobs are built** in `solution/`, with unit tests (`./test`) and evals. Also built today: `/nsit-rules` (kept list), the reminder on every message, the shell check, the python3 launcher check. The brief's four extension ideas aren't built (DECISIONS line 3).
- **The final eval set** ran on `6f7dbd6` (Sonnet, scored): every scored variant passes under "2 of its first 3 valid runs". Job 3 scope c: 7 of 12 against 11 of 12 on `6e73aa8`, recorded as pointing at the reminder unit, not proven; the unit stays (the person's call). Results are in README "How it was tested" and `evals/README.md` Results. The grades are in the shared trials folder's `grades-8dec/`, because `evals/results/` is gitignored and its newest folders are from 7 Dec.
- **Main** `b30227e`: CI `ci` and `check` green. The tree is clean apart from untracked `.worklog/` entries.
- **Finishing** (`notes/spec.md`): the summary and known edges are up to date as of `3e88fa7`; boxes stay only for planned work.

## Done since the last checkpoint, with proof

Each commit passed `./test`, a `reviewer` in this checkout with nothing open (verdict stamped), and CI (`ci` and `check`):
`893e5bc` guard forms · `0e41a34` reviewer.md shell-comment line · `1cfee9c` shell check · `3cfe8ce` said line · `2dda8ef` job 3 scope b task option · `6e73aa8` python3 launcher check · `6f7dbd6` reminder on every message (3 fix rounds, the third approved by the person) · `03ba7ff`, `52fa66c`, `3e88fa7` spec docs and fixes · `a2ae33a` README pass · `f2cd09a` scope c record · `ebde9aa` results · `15ea12f` keytool storepass fix · `9b59659` pass rule · `53571e9` evals rows · `3f83db8` comments pass (same bytecode, 52 files) · `feaf933` run.sh comments (same code) · `b30227e` `/nsit-rules`.
Eval runs: the full set on 6f7dbd6 and the scope c follow-ups, run by the job 4 session (ids in `evals/README.md` Results), Sonnet scored, Haiku smoke runs apart.

## Open

- **Note no excerpt** (finishing session): `note-no-excerpt/note-no-excerpt-r1-on-b30227e.patch` in the shared trials folder, sha256 c01f47fb… When a prompt mentions a secret, the session note stores the not-quoted marker instead of the excerpt. It also re-records 16 kept-list fixture entries. It quotes the person ("goes ahead of everything at slice 3"), but there's **no word from the person in this session yet**: "land note fix" or "note fix waits".
- **Plain line r3** (finishing): `plain-line/plain-line-r3-on-feaf933.patch`, sha256 02fa4f58… The landing review found 1 bug: an exact repeat of a kept rule prints "not kept: … duplicate of r1" in a turn where no rule changed, which breaks the bar "add nothing to turns where no rule changed". Rounds used: **the person decides** "one more round plain line" or "plain line stays parked". Needs `--3way` after the note fix.
- **Memory notes** (job 5 session): `reminder-fix/memory-notes-split-on-53571e9.patch`, sha256 ce743a1f… **Approved** ("land memory notes"); lands **last**. It changes CLAUDE.md (eval rules to evals/CLAUDE.md, one ask-first line, an "Open X when Y" list, the Commits bullets split into 12) and adds `memory/`. Recheck that it applies on current main; full review.
- **Kept list follow-up:** the `[ \t\r\n]` command match, which I suggested, may fail the unsafe way if Claude Code ends a command name at a no-break space (`/nsit-rules<NBSP>yes` would run the skill while the hook reads "yes" as approval). Unprobed; with the kept list session.
- **Held or parked:** single-file ask (lands only if expiry e or a fails; both passed 3/3); guard case; reader; clear-values; wide single-dash; spec boxes 1–3.
- **Landing rules this session** (one-off, for this landing run): the person's order and "nothing else lands"; a patch outside their list, or one changing CLAUDE.md, needs their own word here, not a peer's relay; tell reviewers not to read system manual pages (each one stops the session on a prompt).

### Proposed CLAUDE.md lines

1. In the Commits bullet, after "commit at the end of each unit…": "A patch whose review finds nothing open lands without asking; tell the person after. Ask first only when it changes one of their calls or drops something the brief needs." (the person, 8 Dec)
2. In the Commits bullet, after the reviewer line: "Reviews may run side by side as general-purpose stand-ins in separate clones; the one `reviewer` agent runs in this checkout at landing and rechecks only what a clean rebase touched; a conflict means a full review." (the person, 8 Dec)
3. In the Commits bullet, after the reviewer line: "A review of a fix or a spec box checks its listed cases and what it breaks; anything new goes on the known-limits list unless it leaks a secret or breaks a job." (the person, 8 Dec)
4. In "Brief subagents with the same rules": "…and tell reviewers not to read system manual pages: each one stops the session on a permission prompt." (the person, 8 Dec)
5. The nine proposed lines from 7 Dec, still waiting: `git show be6ffee:notes/handoff.md`, "Proposed CLAUDE.md lines".
Check each against the memory-notes patch before proposing, since it rewrites CLAUDE.md.

## Decisions taken

- The person's calls behind each landed unit are in DECISIONS (keep -S, reminder stays, scope c record, Read scoped for /nsit-rules, keytool "leave the short ones", pass rule).
- Not recorded in DECISIONS: the review bar "anything new goes on the list unless it leaks a secret or breaks a job" (*agreed*); the code hold while the full set ran on 6f7dbd6 (*agreed*); shell-block and plain-cat dropped (*agreed*, from the last checkpoint); the parallel-review landing method (*agreed*).

## Next step

Wait for the person's calls on the note fix and plain line, land them per the calls, then the memory notes last. First command: `git status --short`.
