# Kept list command landed

**Their words:** none since the last entry.

**What I did:**
- The `reviewer`'s fix check of the kept list reported nothing open and recorded its verdict. Read is scoped to the two plugin folders and fails safe if the rule doesn't resolve; the diff from the reviewed version adds nothing else; the fixture guard is sound. I committed `b30227e` (`./test` passed in the hook, `git commit` exit 0) and pushed it.
- Its two notes went to the kept list session. First: the `[ \t\r\n]` narrowing, which I had suggested, may fail the unsafe way. If Claude Code ends a command name at a no-break space, `/nsit-rules<NBSP>yes` would run the skill while the hook reads "yes" as approval of an open proposal. Neither direction was probed. Second: a symlink under a scoped folder may be pre-approved by its in-project path.

**Files changed:** in b30227e: SKILL.md, main.py, nominate.py, tests and fixture, README, DECISIONS, the two manifests, work-log entries; this entry.

**Where it stands:** kept list pushed; I haven't checked its CI yet. Unit report: `./test` 0, `git commit` 0, reviewer: nothing open on the fix check (the landing review had nothing open; the person called the Read fix), fix rounds: 1, escapes: none counted, but my own review suggestion may have moved NBSP to the unsafe side (unprobed). I'm waiting on the person for note-no-excerpt and plain line. Memory notes last.
