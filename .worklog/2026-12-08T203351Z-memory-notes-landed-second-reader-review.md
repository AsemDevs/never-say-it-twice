**Their words:** land quote refusal. land job 2 fixes

**What I did:** The reviewer on the memory notes reported nothing open, with two notes. First, the DECISIONS-writing rule now in evals/CLAUDE.md won't be loaded by a session editing DECISIONS.md without touching evals/. Second, memory/handoff.md's "commits after the sha" check always shows the checkpoint commit itself. I committed the memory notes with the untracked work-log entries as a9ae3c2 (pre-commit `./test` passed) and pushed main. CI `ci` and `check` both passed. I then applied the second-reader DECISIONS §18 line; `./test` passed. A fresh `reviewer` is checking it, still running, no result yet. The person approved the quote refusal and the job 2 fixes; they land after the second-reader line, one unit each, each with a full review here.

**Files changed:** CLAUDE.md, DECISIONS.md, evals/CLAUDE.md, memory/ (in a9ae3c2); DECISIONS.md (second-reader line, not yet committed).

**Where it stands:** not finished: waiting for the reviewer on the second-reader line, then the quote refusal and the job 2 fixes.
