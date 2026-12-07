# Handoff

Written 2026-12-07T102634Z, on top of 8cacb0434cb69ebf3c31b779123647ecffbec97d.
The person asked for a `/checkpoint` after the spec and the scrubber fix were pushed and CI passed, before job 3.

## Where we are

- **Slice 1, job 1: done.** Its latest reruns (7 Dec, after the job 6 guards) all passed on `claude-sonnet-5-5`:
  - `20261207T092851Z-job1-correction-a-plugin`;
  - `20261207T092925Z-job1-correction-b-plugin`;
  - `20261207T093006Z-job1-correction-c-plugin`;
  - `20261207T093040Z-job1-recall-e-plugin`.
- **Slice 2, job 6: done**, committed and pushed in `1ba18d2` and `685fe16`. All runs are `claude-sonnet-5-5`, one each, all valid:
  - **control** a, b and c fail (`…092310Z`, `…092354Z`, `…092452Z`);
  - **plugin** a and b pass, c fails (`…092549Z`, `…092633Z`, `…092722Z`);
  - **the bar is met.** In c the frozen word list missed the correction, which is a recorded finding.
- **The scrubber fixes: done.** `8cacb04` is pushed, and CI `ci` passed on the full sha with all three jobs.
  - The anchor fix is in: `config/api_key::<short value>` drops the value.
  - The Windows-path fix was dropped (the person's call). Redacted Windows path folders are now a recorded, tested cost (DECISIONS §15).
- **The spec for everything left: `notes/spec.md`** (`f7e5e1e`, pushed). It holds:
  - jobs 2 to 5, each with its approved scenario word for word, files, pass line and checklist;
  - Finishing;
  - the order and estimates;
  - the six eval proposals that aren't agreed.
- **Next slice: job 3**, then 4, 2, 5, then Finishing (the spec's order, *mine*). The four job scenarios are approved, and each yes covers its probe and its 3 + 3 runs.
- **Staged files for jobs 2 to 5,** outside the repo: `/Users/Shared/nsit-trials/staged-jobs-2-5/evals/` (`projects/` and `scenarios/`, laid out as the repo's `evals/`). Each moves in with its job's unit.
  - Job 4's two commands were checked on fresh copies.
  - The grader names and settings, and job 2's `between` and `session3_target` keys, are placeholders until each probe.
  - Don't delete this folder with the trials.
- **Finishing:** none built. Its list, with the items added today, is in `notes/spec.md`. `./check` still FAILs on two things:
  - the README is still the brief;
  - the secret scan flags `evals/run:86` (mine to reword) and two committed work-log lines (`sk-learn-…` and `oracle://app:<password>@`), which the person rewords by hand.

## Done since the last checkpoint, with proof

- `685fe16` docs: job 6 eval results, and job 1 rerun after the guards. This is the job 6 session's work; the runs are above.
- `f7e5e1e` docs: spec for jobs 2 to 5, the scrubber fixes and finishing.
  - Review: 1 bug (the count of proposed CLAUDE.md lines), fixed; the fix check found nothing open. 7 nits.
- `8cacb04` fix(scrub): a short value after a secret-named anchor path is dropped.
  - First review: 1 bug (escapes like `"…` let through by the backslash exception), plus 5 nits.
  - Fix check: 1 bug (octal, NUL and regex escapes). Two rounds, so I stopped.
  - The person said "yes drop backslash fix". The final review found nothing open, with 3 nits.
  - 2 escapes; no `reviewer.md` lines (the person's call).
  - CI run 47799643119 succeeded on `8cacb0434cb69ebf3c31b779123647ecffbec97d`.

## Open

- **Job 3:** not started. It brings in `ledger` and `job3-scope.json` from the staged folder.
- **The §15 line break:** the final scrubber review found that DECISIONS §15 lost the line break before (d), so (d) renders inside (c). It's planned for job 3's unit, which touches DECISIONS.
- **Nits, recorded, not fixed:**
  - **spec:**
    - "applied here, in review" is now stale;
    - job 4 doesn't meet proposal 3 (its competing instruction is in the README);
    - the demo run replacing the tmux run isn't in DECISIONS;
    - job 4's Files list understates its three scenario files and templates;
    - whether "yes job 4 scenario" covers variant d;
    - "Bash denied" is credited to job 1;
    - job 3 cites §1 and §7 where the table says §1 and §2;
  - **scrubber:**
    - `_LAST_WORD.search` is quadratic on a very long anchor path;
    - `api_key ::` (a space before `::`) keeps the value;
    - `secrets/api_key.txt::…` keeps the value, as it did before the split;
    - "first 8+ characters" is looser than the code;
    - a trailing space in §15;
    - `Ec2Instance…` is built in four places;
  - **job 6's nits** stay listed at `0513e53:notes/handoff.md`; the earlier scrubber nits are at `636371a:notes/handoff.md`.
- **The "kept: …" receipt:** approved, not built (Finishing).
- **Deadline:** Wed 9 Dec 2026, 09:00 CET (order only).

### Proposed CLAUDE.md lines

1. After the deadline bullet (carried over): "Until hand-in, work only on the plugin and its evals: no new dev tooling (the scorer never sees it)."
2. In the Evals bullet (carried over): "Graders decide from data (what a session ran or wrote), never by parsing prose or shell; only a plain, clear case decides, and anything mixed or unclear makes the run invalid, with the reason."
3. In the Files bullet (carried over, if the person means it to stand): "Read only inside the repo and the trial folders, never elsewhere on the machine."
4. In "No 'done' without proof" (carried over): "Tests never depend on the person's PATH or machine: build what they need (a temp bin folder, fake files) in the test."
5. In the Evals bullet's "ask the person before any run" (new, 7 Dec): "…; once the person approves a job's scenario, that one yes covers its probe run and its 3 control and 3 plugin runs."
6. In the Escapes bullet (new, 7 Dec, only if the person means it to stand beyond today's two scrubber escapes): replace "answered with one proposed `reviewer.md` line…" with "the regression test is the gate; no `reviewer.md` line".

## Decisions taken

- **Not recorded in DECISIONS** (each is in `notes/spec.md`), for job 3's unit to add under "Build slices":
  - **the job 2–5 scenarios** are approved word for word, and one yes per job covers its probe and runs (*agreed*, "yes to all four scenarios, job 2 to job 5");
  - **the order** (scrubber fixes, then jobs 3, 4, 2, 5, then Finishing) and the estimates redone from job 6's real time (*mine*);
  - **scrubber hardening goes after the jobs** (*agreed*): URL credentials on `//user:pass@` with no scheme part (*agreed*), the JWT bound, and gitleaks shapes with attribution;
  - **Finishing additions** (*agreed*): install from the repo in a clean profile; the `plugin-validator` agent; `/security-review`; test comments reworded without variants or dates; eval results in the repo without transcripts, costs or trial paths; one interactive run of all six jobs that doubles as the demo and replaces "job 1 once through tmux";
  - **`./check`:** the person rewords the two work-log lines by hand, and I reword `evals/run:86` (*agreed*);
  - **job 5:** once a proposal is accepted, the plugin retires its own rule on that line (*mine*);
  - **template details:** `add_note` removed from `orders-cutover`; job 4 split into three scenario files; job 4's grader setting lets session 1 name the working command (*mine*).
- **Recorded in DECISIONS §15** (`8cacb04`):
  - the anchor fix;
  - the Windows-path redaction as an accepted cost ("yes drop backslash fix");
  - no `reviewer.md` lines for the two escapes.
- **Process only, not for DECISIONS:** the spec went in as its own docs commit (*agreed*, "Own docs commit first"), because the pre-commit hook refuses untracked files.

## Next step

Job 3, from `notes/spec.md`:
1. Bring in `ledger` and `job3-scope.json` from the staged folder, and restore §15's line break.
2. Record the unrecorded decisions above.
3. Run the probe, then build the reminder change with tests and the `scope` grader.
4. Run 3 control and 3 plugin runs.
5. A fresh reviewer, then commit, then push on approval.

First command: `./test`. Then read the job 3 section of `notes/spec.md` and `/Users/Shared/nsit-trials/staged-jobs-2-5/evals/scenarios/job3-scope.json`.
