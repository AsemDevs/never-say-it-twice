**Their words:**

one more comments only patch, same rule, for the shell files under solution, starting with the launcher: take out dates, section signs, "the person" and review history, keep what explains the code. proof: each file is byte identical before and after once comment lines are stripped, and it still parses. patch to slice 3

**What I did:**

- The landing session ("slice 3") sent its review of the comments pass. It found one bug and made three notes. It said it had run the bytecode proof (52 files, all the same) and `./check`, and that both were clean.
- I remade the patch on main `53571e9` in a scratch clone, and it applied cleanly.
- The bug: a dedupe test's docstring said a pair was "neither a contradiction nor apart", but the code returns "apart". I fixed the docstring.
- The notes:
  - I reworded shellwatch's module docstring to name the two cases where a change isn't told.
  - I took out the markers the pass had missed in scrub.py and in three test files; most came in with the keytool fix.
  - I made handwritten.py's comment on `expiry._flat` say all of what it checks.
- A wider sweep found only test data left. I also rewrapped three lines my edits had pushed over 120 characters.
- I moved run.sh out of round 1 and into the shell patch you asked for, so each patch has its own proof.
- Round 1 proof: same_bytecode.py, 52 files compared, all the same. `./test` in the clone passed 6 of 7; "git hooks are on" can't pass in a clone.
- Shell patch: run.sh is the only shell file under solution. I took out the two section-sign pointers (written as "DECISIONS, Hook language"), one "the person's call, 8 Dec" and one "fix round 1, 8 Dec".
  - I wrote a proof script, same_code.py, which strips comment lines, needs the rest byte identical, and runs `sh -n`. It passed on 1 file, and a control with a changed code line was caught.
  - `./test` in its clone passed 6 of 7, the same hooks check.
- I sent both patches, with their sha256 values, to slice 3.

**Files changed:**

- in this repo: this entry only;
- in the shared trials folder: `comments/comments-round1.patch`, and `shell-comments/` with `shell-comments.patch`, `same_code.py` and a README.

**Where it stands:** waiting for slice 3 to land both patches, or to send findings.
