**Their words:** none since the last entry.

**What I did:**
- The checker confirmed all four limits against the code, with probes, and confirmed both corrected sentences.
- It found 1 bug in my wording: "all three are told after the call" is false for `install -d`. That command makes only empty folders, and the after-call check lists files and links, not folders. The same holds when the guarded folder isn't the last path. I rewrote the sentence: only the `xargs` wrapper case and the letter-case case are told after the call, and nothing tells `install -d` until a file is written there.
- From its notes, I added the shell pre-check to the "Letter case on a Mac" entry's not-covered list.
- I left its other note alone: how-it-works says "a read never is" refused, and `git rm -n` is a dry run rather than a read. It is recorded as a limit.
- `./check` had no FAIL. A fresh fix check of the two edits is running.

**Files changed:** this entry; DECISIONS.md in the scratch clone.

**Where it stands:** not finished, waiting on the fix check. Fix rounds: 1.
