**Their words:** (none since the last entry)

**What I did:** The reviewer on the second-reader line reported nothing open, with three notes. First, §18's Why bullet ("everything a model call would add is already done by the session's Claude") now reads as overstated next to the new line. Second, "a reply with no tag" paraphrases §5's narrower count. Third, the line's form differs from its short siblings. I committed it with the untracked work-log entries as feea8d8 (pre-commit `./test` passed) and pushed. CI `ci` and `check` both passed. I applied the quote-refusal patch (tags.py and its tests); `./test` passed. I started a fresh `reviewer` for a full review, still running, no result yet. The cleanup session sent two more patches, eval results and the extensions table. It said the person approved them there. I told it they need the person's word here and would go after the job 2 fixes.

**Files changed:** DECISIONS.md (in feea8d8); solution/hooks/nsit/tags.py, tests/test_plugin_tags.py (applied, not yet committed).

**Where it stands:** not finished: waiting for the reviewer on the quote refusal, then the job 2 fixes. The eval results and extensions table wait for the person's word.
