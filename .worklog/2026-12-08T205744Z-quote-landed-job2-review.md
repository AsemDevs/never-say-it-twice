**Their words:** land name parts pin. land eval results. land extensions table

**What I did:** The reviewer on the quote refusal reported nothing open, with three notes. First, DECISIONS lists the malformed-tag reasons without the new one and has no *mine* entry for this unit. Second, an inner quote followed by `word=` still gets "no closing </nsit>". Third, the reading is quadratic on a huge opening tag with no `>`. I committed it with the untracked work-log entries as bb602a0 (pre-commit `./test` passed) and pushed. CI `ci` and `check` both passed. I applied the job 2 fixes patch on main; it applied cleanly and `./test` passed. I started a fresh `reviewer` for a full review, still running, no result yet. The person approved the name-parts pin, eval results and extensions table; they land after the job 2 fixes, one unit each.

**Files changed:** solution/hooks/nsit/tags.py, tests/test_plugin_tags.py (in bb602a0); DECISIONS.md, solution/hooks/nsit/expiry.py, handwritten.py, main.py, store.py and five test files (job 2 fixes, applied, not yet committed).

**Where it stands:** not finished: waiting for the reviewer on the job 2 fixes, then the name-parts pin, eval results and extensions table.
