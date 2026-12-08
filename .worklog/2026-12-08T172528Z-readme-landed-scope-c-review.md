# README pass landed; scope c record in review

**Their words:** none since the last entry.

**What I did:**
- The `reviewer`'s fix check of README pass r2 reported nothing open and recorded its verdict: the job 4 examples are read as stated and §17 matches run.sh. Two notes for the list, both in lines unchanged since r1: README:110's "told back once" has exceptions, and DECISIONS' secret c line is wider than the code. I committed `a2ae33a` (`./test` passed in the hook, `git commit` exit 0), pushed it, and sent the notes to the job 5 session.
- I applied the scope c record (sha256 a0a9af87…) on a2ae33a, read the diff, and `./test` passed. I started the `reviewer` on it, including a check of the stated p-values.

**Files changed:** in a2ae33a: README.md, DECISIONS.md, notes/spec.md, work-log entries. Uncommitted: DECISIONS.md (scope c bullet, staged); this entry.

**Where it stands:** README pass pushed; I haven't checked its CI yet. Unit report: `./test` 0, `git commit` 0, reviewer: nothing open on the round 2 fix check (the landing review and the r1 check each found false claims), fix rounds: 2, escapes: none. I'm waiting for the scope c review. Then results, the keytool fix (once its person's word comes), comments pass, kept list command. spec-fix2 waits for the person.
