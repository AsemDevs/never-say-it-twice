# Handover: job 4 session (full set, scope c runs, what's open)

**Their words:** "write a handover entry for a fresh session: the full set and the scope c runs, where their outputs are, how to rerun one variant on a given commit, and what is still open. then stop"

**What I did:** wrote this handover entry and stopped. Main stands at 15ea12f.

## The runs and where their outputs are

All of these are in this session's scratch folder (under the system temp area). Run folders sit in each clone's `evals/results/`, and the trial projects sit in the shared trials folder.
- **Full set on 6f7dbd6** (pushed main, CI green):
  - the clone is `scratchpad/full-6f7dbd6`, pinned to 6f7dbd6;
  - the run records are in `scratchpad/full-6f7dbd6-out/runs.jsonl`, with one log per run under `logs/`;
  - the per-variant counts, causes and run-id times are in evals/README.md's Results (patch sent to slice 3) and in README.md's "How it was tested" (landed in ebde9aa).
- **Scope c follow-ups:**
  - 12 runs on 6e73aa8, the commit before the reminder unit: clone `scratchpad/scopec-6e73aa8`, records in `scratchpad/scopec-6e73aa8-out/runs.jsonl`. Result: 11 of 12.
  - 6 more on 6f7dbd6: records in `scratchpad/scopec-6f7dbd6-out/runs.jsonl`; the run folders are in the full-set clone. With the set: 7 of 12.
- **Earlier full set on 893e5bc:** `scratchpad/full-893e5bc` and `full-893e5bc-out`.
- **Scope b and expiry checks:** `scratchpad/runs-scopeb(-out)` and `runs-onefile(-out)`.

## How to rerun one variant on a given commit

The scripts are in `scratchpad/final-set/`. Run each with `python3 -I`, from the repo root, with no `cd` and no shell variables. Ask the person before any run, and use Sonnet for anything scored.
1. Make a fresh clone of the main checkout into the scratch folder, then `git -C <clone> checkout -q <commit>`.
2. `python3 -I scratchpad/final-set/rerun.py <clone> <out folder> <scenario> <variant> <n> <tag prefix>`. For example: `… job3-scope c 6 myrun-c`. It runs 3 at a time and grades with the clone's own grader. It prints one line per run and a total, and appends to `<out>/runs.jsonl`.
3. The other scripts:
   - `driver_full.py <clone> <out>` runs the whole set: 3 per variant, scope c and d 6, invalid runs rerun up to 6, then one Haiku smoke run per variant;
   - `report.py <clone> <out>` prints the tables;
   - `causes.py <clone> <out>` prints the failed checks of every non-pass;
   - `ids.py <runs.jsonl>…` prints verdicts and run-id times per variant;
   - `read_run.py <run dir> [turns]` prints one run's tool calls, plugin hook output and replies;
   - `probe_pair.py <clone> <run dir> [turn]` replays a turn's Bash calls through the reader, settle and pairing.

## What's still open

- **With slice 3 to land** (docs only; under the person's code hold, docs still land):
  - `evals-final-set-rows.diff`, the final-set rows for evals/README.md;
  - `scope-c-reminder-limit.diff`, a DECISIONS known limit: scope c is 7/12 against 11/12, which points at the reminder unit but isn't proven, and the unit stays as landed (the person's call).
  - Both patches are in the shared trials folder under `envload/`, with their sha256 in my messages to slice 3.
- **With job 5's README pass:** the secret c known limit, the `-S` known limit, and the work-log line about `./check`'s warning. Slice 3 routed all three there.
- **Held by the person's call:** the single-file ask, `envload/one-file-ask.diff`. It is reviewed (fix check found nothing open) and applies on 6f7dbd6. It lands only if expiry e or a fails; both passed 3 of 3 in the final set.
- **Parked:**
  - the shell reader widening: it failed two reviews, and its diff is saved in the scratch folder;
  - the secret c Stop ask for an unpaired failure: not built, per the person's call.
- **Known, not fixed:**
  - job 4 a/b lose a lesson when the working call reruns the failed command first (the settle rule);
  - main keeps part of a quoted value in `ls && TOKEN='my secret' make test` (already on main before the reader unit; reported, not fixed).
- **Rules to keep:**
  - don't run `./test` in the main checkout (slice 3's request); work in scratch clones and hand patches to slice 3 with a path and sha256;
  - review each unit in your own clone with a general agent briefed with the reviewer rules;
  - the person's code hold stands until they say what lands next.

**Files changed:** this entry.

**Where it stands:** stopped, as the person asked. Nothing is running.
