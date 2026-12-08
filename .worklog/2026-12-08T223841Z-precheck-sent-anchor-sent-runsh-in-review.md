**Their words:**

two small units after the pre-check, a failing test first for each. one: a build folder below the top, like packages/web/dist, still counts as where an anchor moved. skip any folder git ignores, at any depth, but never the folder that holds the anchor's own file. two: run.sh leaves its sleep process alive after each hook call; end it with the call. do not change how the hooks start otherwise. patch and sha to slice 3

**What I did:**

- Edit-guard pre-check:
  - The fix-check agent (briefed with `reviewer.md`) reported "nothing open" on round 1. Its three notes: rsync `-t` and `cp -rt`; a here-document inside `$(…)` makes the command unreadable; a few option forms.
  - Main had moved to `1a92846`, where slice 3 had landed own-parts. I re-applied the refactor and the feature on a fresh clone. The README's limits line conflicted with main's new digest line; I kept main's line and my change. `./test` passed 6 of 7 (the git-hooks check can't pass in a clone).
  - I cut two patches into the shared trials folder (refactor a0d1b640…87ca4; feature on 1a92846 plus refactor, 2ae6d0b5…b6062) and sent them to slice 3. Slice 3 replied that the person said "land edit-guard pre-check" in its pane, so they go in its batch 4. It said these two small units aren't on the person's list and need their word there.
- Anchor ignored folders, in a fresh clone of `1a92846`:
  - Two tests first: one failed (a literal in packages/api/out was called "moved"); the other guards the anchor's own folder.
  - Fix: one `git ls-files --others --ignored --exclude-standard --directory` per search lists the folders git ignores. The anchor search skips them, at any depth, except the one holding the anchor's own file. DECISIONS updated.
  - `./test` passes 6 of 7.
  - The review agent reported "nothing open", with two notes: handwritten.py still skips only top-level build folders, and the new tests read the developer's global git excludes.
  - I cut anchor-ignored-folders-on-1a92846.patch (sha256 877acbaa…e5ce) into the shared trials folder and sent it to slice 3.
- run.sh timer, in a fresh clone of `1a92846`:
  - A test first, using a `sleep` stub that records its pid. It failed: the timer was still alive after the call.
  - My first fixed version showed the test was racy (the timer was stopped before it started), so I made the stub's check take 0.3 s with the real `sleep`. I confirmed the test fails on the old run.sh and passes on the new one.
  - Fix: the killer subshell traps TERM and ends its own `sleep`, and the launcher waits for it. Nothing else in how the hooks start changed. DECISIONS updated.
  - `./test` passes 6 of 7.
  - A review agent is running now; I don't have its result.

**Files changed:** this entry. Outside the repo: scratch clones and three patches in the shared trials folder.

**Where it stands:**
- The pre-check is with slice 3 (batch 4, approved by the person there).
- The anchor patch is with slice 3, waiting for the person's word in its pane.
- run.sh is waiting on its review.
