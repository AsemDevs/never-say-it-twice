**Their words:**

yes to the fetch line. anchor only: the kept list's stale rename patch already adds GIT_NO_LAZY_FETCH, a partial_clone check and the _branch skip in expiry.py, so once it lands put your anchor fix on top and use its partial_clone, one check not two, then a fresh fix check. pre-check round 3, only the two findings, a failing test first for each. if its check finds anything open, land round 2 and list both as known limits. first save both patches with their sha256 to the trials folder and write a handover entry in the work log, i will clear this pane after it

**What I did:**

- A stop hook asked for `./test`. I said why not in the live checkout and showed the scratch runs on `d457eec` (6 of 7 in both clones, the git-hooks check can't pass in a clone).
- I saved both patches as they stand on `d457eec` into the shared trials folder (own-parts/), with sha256 below.
- I wrote this hand-over. I built nothing for round 3 or the anchor rebase, since the pane is about to be cleared.

**Files changed:** this entry; two patches in the shared trials folder.

**Where it stands:** hand-over for a fresh session. Nothing is running.

---

## Hand-over (8 Dec, 23:49 UTC; main at `d457eec`, batch 4)

### How work goes here

- Build in a scratch clone (`git clone -q https://github.com/AsemDevs/never-say-it-twice.git <scratchpad>/<name>`), never in the live checkout: slice 3 lands there.
- Tests first. `./test` in a clone passes 6 of 7; "git hooks are on" can't pass in a clone, and the person accepts that.
- Review with a general-purpose agent briefed with `.claude/agents/reviewer.md`, in the clone only, told not to run the verdict command. Fix checks review only the named fixes.
- Send each patch (path + sha256) to the session "slice 3: spec gaps and job 3" with SendMessage. Slice 3 lands, commits, pushes and reports.
- When the stop hook asks for `./test`, say plainly that the live checkout has only work-log changes from this pane plus slice 3's work, and show the scratch run.

### Landed today, from this pane's work

- Own-parts (the own-folder guard judges each part of a command), round 3: in batch 2 (`1a92846`).
- Docs lines: the "hook path" reviewer line and the README digest line, in batch 1.
- Batch 4 (`d457eec`): the scanner refactor (redirect targets kept apart from words) and the run.sh timer (the check's sleep ends with each call). Slice 3's notes on run.sh, not acted on: on TERM, the killer exits without reaping its signalled sleep, so it can outlive the call for a moment; with SIGTERM ignored at start, each call waits the full limit.

### Open 1: edit-guard pre-check (refuse a plain shell write that names a path guard's folder, before the call)

- Saved: own-parts/edit-guard-precheck-r2-on-d457eec.patch, sha256 `f69912d0ee2d27eb5d6cc3e3fb5f72104d4965326dc6dc77cb9911b452153e07`, a git diff on `d457eec`. The scratch clone is `pc2`.
- History:
  - The unit review found git dry runs refused; round 1 fixed that.
  - Slice 3's landing review found `git checkout <branch>` refused (an escape); round 2 fixed that, plus `rsync -t` / `cp -rt`, wrappers (`if`/`while`/`until`, `sudo -u`, `env -u`, `nice -n`) and the shellwatch docstring.
  - The approved "checkout" reviewer line is already in this patch's `.claude/agents/reviewer.md`.
- **Next: round 3, the person's call ("only the two findings, a failing test first for each"):**
  1. `git checkout` without `--`: every word after the first plain one is a path. A word holding `*`, `?`, `[` or `{` is a path (a branch name can't hold them). The first plain word counts only if it's on disk. Cases: `git checkout docs/*.md`, `docs/{a,b}.md` and `git checkout HEAD docs/gone.md` must be refused, while branch names and `git checkout main` from inside the folder still go through.
  2. `git clean -e <pattern>` / `--exclude`: skip the value (`_GIT_VALUED["clean"]`). `git clean -fdx -e .env` under a guard on `.env` must go through.
  - Then a fresh fix check of those two only. **If it finds anything open: send round 2 as it is (the saved patch) and list both findings as known limits in DECISIONS** (the person's call).
  - Round 2's fix-check notes, not to act on: `git checkout docs` with a same-named branch is refused; `env -C` / `sudo -D` change the folder; `sudo --user` and `timeout` aren't read through.
- The person already approved landing it in slice 3's pane ("land edit-guard pre-check").

### Open 2: anchor ignored folders (skip folders git ignores, at any depth, except the one holding the anchor's own file)

- Saved: own-parts/anchor-ignored-folders-r1-on-d457eec.patch, sha256 `8586fdf265bd4012d09f08b538831ca96cd6b3b915f9018254b7bed16e54d09b`, a git diff on `d457eec`. The scratch clone is `an2`.
- It holds:
  - `Files.ignored` / `Files.skipped`;
  - a partial-clone check (`git config --get-regexp '^(extensions\.partialclone|remote\..*\.promisor)$'`);
  - `GIT_NO_LAZY_FETCH=1` in `_git_env`;
  - the partial-clone test (a local file:// promisor, a sparse clone; it checks that no new pack appears);
  - Anchors tests isolated from the machine's git config;
  - DECISIONS wording.
- **Next, the person's call ("anchor only"):** wait for the kept list's stale rename patch to land. It adds `GIT_NO_LAZY_FETCH`, a `partial_clone` check and the `_branch` skip in expiry.py. Then rebuild the anchor fix on top of it:
  - use its `partial_clone`, one check not two;
  - drop this patch's own `GIT_NO_LAZY_FETCH` and config check;
  - keep the test and the isolation;
  - then a fresh fix check, then send to slice 3. The person approved this unit; slice 3 says a fixed patch lands without asking again.
- Fix-check notes to weigh when rebuilding: `remote.origin.promisor=false` counted as a partial clone, and the new test passes on git 2.44+ with either guard alone.

### Approved, not yet written

- **Reviewer line, "fetch"** ("yes to the fetch line"). Merge into `.claude/agents/reviewer.md`'s sentence about what reaches the code from outside the text: "for a new git call, check it can't reach a remote or run outside code: lazy fetch in a partial clone, submodules, hooks, credential helpers". Send it with the anchor patch.

### Escapes today: 2

- The pre-check's `git checkout` bug and the anchor search's fetch in a partial clone, both found by slice 3's landing review.

### Scratch

The session scratchpad holds the clones `own4`, `stack1`, `anchor1`, `sleep1`, `pc2` and `an2`, and the checks/ scripts. A reboot may clear them; everything needed is in the two saved patches above.
