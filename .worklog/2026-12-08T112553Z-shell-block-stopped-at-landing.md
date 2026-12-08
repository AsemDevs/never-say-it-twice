**Their words:**

(none since the last entry; a message came from the slice 3 session, not the person)

**What I did:**

- Slice 3 stopped the shell-block patch at its landing review.
  - It found 3 bypasses and 2 bugs, all by reading:
    - a `cd` in an earlier call or a subshell isn't followed, and `cd` into the plugin's folders now passes;
    - a program fed by a heredoc (`python3 - <<'EOF'`, `git apply`, `patch`) writing the plugin's files passes, which main denied;
    - a guard with no plain folder in it (`**/migrations/**`, `*.lock`) makes every tree write match, so `git checkout main` and `rm notes.txt` are blocked;
    - `source`, `eval` and `bash -lc` count as writes anywhere, so reads after them are blocked;
    - a bare `git clean -fd` passes.
  - It sent 4 notes.
  - It said my last two fixes hold. It put its tree back on `70165b5` with the patch stashed, and asked for no new round until the person decides.
- I counted these as escapes of my unit's review: the reviewer and both fix checks let them through.
- I did not start a new round. I reported to the person with a recommendation and a proposed reviewer line.
- The tag unit's review is still running in the background.

**Files changed:** this entry only.

**Where it stands:** shell block is waiting on the person's call. The tag unit is waiting for its review.
