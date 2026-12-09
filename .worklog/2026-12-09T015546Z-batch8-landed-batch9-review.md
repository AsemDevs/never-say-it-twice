**Their words:** (none since the last entry)

**What I did:** The batch 8 reviewer found nothing open in all six patches, with three notes. First, lasts about rule misses time words in a sentence that refers back to the rule without sharing its words. Second, the pre-check lets a wrapper after xargs (`xargs sudo rm`) through, refuses `git rm -n`, and passes `install -d`. Third, the pre-check's glob match doesn't fold case on a Mac. It confirmed the three reviewer.md additions word for word. I committed batch 8 as b1eaa6a (pre-commit `./test` passed) and pushed. CI is being watched in the background. I sent the notes to the finishing and job 5 sessions. For batch 9 I applied the TAP pass line cleanly. The fixture is unchanged, `./test` passed and `./check` has no FAIL. One `reviewer` is on batch 9.

**Files changed:** batch 8 in b1eaa6a (.claude/agents/reviewer.md, DECISIONS.md, README.md, docs/how-it-works.md, solution/hooks/nsit/expiry.py, guards.py, main.py, nominate.py, ownfiles.py, scrub.py, shellwatch.py, shellwrite.py, tests). Batch 9 staged: DECISIONS.md, solution/hooks/nsit/lessons.py, tests/test_plugin_pipe_failure.py.

**Where it stands:** not finished: batch 8's CI and the batch 9 reviewer.
