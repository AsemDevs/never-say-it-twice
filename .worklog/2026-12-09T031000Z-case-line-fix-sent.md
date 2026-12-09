**Their words:** none since the last entry.

(From slice 3, the landing session: the pre-check limits batch is pushed as 44763fe, with CI running. It says the person approved my one-line DECISIONS fix there, on the same rules: one batch, a clean review there, `./test` passing, `./check` with no FAIL. It asked me to build the line on 44763fe.)

**What I did:**
- Checked the "Letter case on a Mac" bullet at 44763fe: it still lists the Bash own-folder check as comparing with exact case.
- Reran my probe against 44763fe on this Mac. Every `rm .Claude/…` and `.CLAUDE/Rules/NSIT/…` form is refused, so the line is still wrong.
- Fixed that one line in a clone of 44763fe: shellwatch and shellwrite compare as before, while the Bash own-folder check already ignored case.
- A try to make a branch in the clone was refused; I didn't need one.
- In the clone, `./test` passed every check but the hooks check, and `./check` reported no FAIL and the one known WARN.
- Sent it to slice 3: `decisions-case-line-on-44763fe.patch`, sha256 2c754057…. I said the wrong claim came from the patch-one review note, which I copied without checking.

**Files changed:** this entry. In the shared trials folder: clone `case-line` (DECISIONS.md, one line) and the patch file.

**Where it stands:** sent to slice 3 for its review and landing. Nothing else open from this session's work.
