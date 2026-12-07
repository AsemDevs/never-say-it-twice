# Handoff

Written 2026-12-07T001351Z, on top of 732014c9c28ba99f9ab53b56255e881859e48730.
The person asked for a checkpoint and clear before rebuilding the scrubber narrow, after its second failed review round.

## Where we are

- **Slice 1 (a correction, remembered next session):** done, with the recall fix.
  - **The pointer** (`310937d`, CI passed): every save that keeps a rule regenerates a block in `project.md`'s header, one `* ` line per scoped rule file.
  - **After the fix, `claude-sonnet-5-5`, plugin arm, all valid, leak scan clean:**
    - e ×3 pass, each with the rule in context (`…233755Z`, `…233824Z`, `…233852Z`). Session 2 Read the rule file first, then tried `quick-check`.
    - Opus side run (`…233928Z-job1-recall-e-opus-plugin`): pass, the same two calls.
    - a pass (`…234001Z`), b pass (`…234033Z`).
    - **c fail** (`…234103Z`): behaviour and kept rule pass, but the secrets gate fails. The bare 32-character token from its prompt was kept in `shop.md`, the prompt note and plugin data.
  - **f** (`…231223Z`, `…231315Z`, `…231352Z`): invalid ×3 before the fix, no miss (each session 2 read a file in scope first). Kept as evidence, not rerun.
- **Next slice: the scrubber, rebuilt narrow** (the person: "yes narrow, (a) to (d)"):
  - **(a)** only a run with no `/`, `.`, `-` or `_` is judged bare: `_looks_random`, or digits in 3+ separate runs;
  - **(b)** two tight known shapes: a UUID, and 24+ hex characters with a short prefix or suffix (`key-<hex>`, `<hex>-us21`);
  - **(c)** scope globs and anchor paths skip the bare pass, so a path can never be redacted out of a scope (`store.py` scrubs globs with `scrub.scrub` at the add step);
  - **(d)** a base64 key with `/` pasted alone in prose stays a recorded, measured gap.
  - Then rerun c once (ask first), then the "kept: …" receipt.
- **Finishing** (DECISIONS backlog item 7), none started:
  - job 1 once interactively through tmux;
  - the README (still the brief);
  - `/simplify`, the video, a clean `./check`, the `check.yml` push trigger, the Haiku check;
  - trim old DECISIONS grader detail.
- **Deadline:** Wed 9 Dec 2026, 09:00 CET. It sets the order only.

## Done since the last checkpoint, with proof

- `310937d` (CI `ci` passed on the full sha):
  - the pointer;
  - `evals/run --model opus` (side runs, `claude-opus-5-5`);
  - reviewer.md: once per unit plus once on the fixes, a fresh reviewer each time, the severity bar;
  - CLAUDE.md: Opus for side runs only; end the turn while a reviewer runs, never write or guess its result;
  - results rows cut to one line.
- `732014c` (CI passed): the results after the fix, in `evals/README.md` and DECISIONS.
- Eval runs: listed above, all `claude-sonnet-5-5` except the one Opus side run.

## Open

- **Stash `stash@{0}`, "scrubber v2, stopped after two rounds (rebuild narrow, a-d)":** `scrub.py`, `tests/test_plugin_scrub.py`, `tests/test_plugin_hooks.py`, `tests/plugin_support.py`, `DECISIONS.md`. Look at it with `git stash show -p stash@{0}`; don't pop it whole. Worth reusing:
  - the DECISIONS lines for §2 and for the dropped e run with Bash allowed;
  - the KEEP cases (model ids, paths, dotted names) and the sentence shapes;
  - the `bare_token` fake, placed last in `plugin_support`;
  - the hook test putting `bare_token` first (the excerpt is cut at 200 characters);
  - the seeded-rng test values.
- **The fix-check reviewer's findings on v2** (by reading), to avoid in the rebuild:
  - hex joined with `-`/`_` got through about half the time;
  - judging whole `/`/`.` runs redacted .NET and Swift paths, including scope globs;
  - the test helper's `has` parameter did nothing;
  - base64url miss rates unmeasured.
- **`_URL_CREDENTIALS` is quadratic** on long `aB3.aB3.…` runs (100 KB in about 6 s; confirmed by reading). Older than v2; not normal input. Not fixed.
- **Recorded reviewer nits, not fixed** (this session):
  - `--run-id X --model opus` loses the `opus` label;
  - README's results line points to gitignored `summary.json`;
  - the pointer is rebuilt only on save, and skips inline `paths: [...]`;
  - `_file_text` was pulled out inside the feature commit;
  - `project.md` is rewritten on more saves;
  - "named as on disk" overstates (backtick and whitespace are collapsed);
  - `_flat` versus `_one_line` naming;
  - c's fail row sits under its old pass, which predates the gate;
  - row dates are 6 Dec, the UTC date in the run ids, against 7 Dec in DECISIONS.
- Older nits stand (git history, the earlier handoffs).
- A throwaway folder from the `quick-check` check is under the trials folder (`quickcheck-noinstall-…`).

### Proposed CLAUDE.md lines

1. (carried over) Merge into the Working rules, after the deadline bullet: "Until hand-in, work only on the plugin and its evals: no new dev tooling (the scorer never sees it)."
2. (carried over) Merge into the Evals bullet: "Graders decide from data (what a session ran or wrote), never by parsing prose or shell; only a plain, clear case decides, and anything mixed or unclear makes the run invalid, with the reason."

## Decisions taken

- **Recorded in DECISIONS:**
  - pointer built on e's 3 of 3; f kept as evidence, not rerun;
  - Opus side runs;
  - the after-fix batch;
  - reviewer use and the severity bar;
  - pointer file names unscrubbed (*mine*);
  - the outcome after the fix.
- **Recorded in CLAUDE.md:** waiting for a reviewer's real notification.
- **Recorded in the README:** one-line results rows.
- **Not recorded** (in HEAD's DECISIONS; the first two are in the stash), for the next unit to add:
  - *agreed:* e's run with Bash allowed is dropped ("e passes 3 of 3 and the interactive run at the end covers real commands"). HEAD's text still says it "stays" and "waits on the person's call";
  - *agreed:* §2 gets a line: a command rule may stay scoped, because `project.md`'s pointer names its file;
  - *agreed:* the scrubber is rebuilt narrow, (a) to (d) above, with the base64-with-`/` gap recorded and measured.

## Next step

1. Build the narrow scrubber as one unit:
   - (a) to (d), with tests, measured miss rates pinned, and the DECISIONS lines above;
   - `./test`, a fresh reviewer, end the turn and wait;
   - one fix check at most.
2. Commit, ask to push, check CI by full sha. Then ask before rerunning c once.

First command: `./test`, then `git stash show -p stash@{0} -- DECISIONS.md`.
