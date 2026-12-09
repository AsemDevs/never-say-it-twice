**Their words:** (none since the last entry)

**What I did:** Cleanup confirmed moment e's rerun passed, and I checked its grade.json verdict ("pass"). The stop-ask light review passed: diff equals patch, `./test`, `./check` with no FAIL, README unchanged. I committed it as a267f6d (pre-commit `./test` passed), pushed, and watched CI: `ci` and `check` both passed. I sent the sha to audit and cleanup. My commit message for a267f6d is looser than the code: the ask fires only in a nominated turn, not after every file-changing turn with no tag. It's pushed, so it can't be amended; DECISIONS and the code are right. Cleanup sent a docs follow-up with the stop-ask results. From the 29 run folders I counted 23 distinct variants, so its README "23 of 23" is right. Its evals/README row says "1 each (21)" where it should say 22, so I asked cleanup for an r2. The follow-up also still needs the person's word here.

**Files changed:** DECISIONS.md, docs/how-it-works.md, solution/hooks/nsit/main.py, tests/test_plugin_hooks.py and .worklog entries (in a267f6d).

**Where it stands:** stop ask done. Waiting for cleanup's corrected docs follow-up and the person's word on it.
