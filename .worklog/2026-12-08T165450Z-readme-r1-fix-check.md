# README pass r1 in fix check

**Their words:** none since the last entry.

**What I did:**
- The job 5 session sent README pass r1 (sha256 02781a32…, matches), on 03ba7ff. It says both false claims are fixed and the three notes taken, including two pointer lines in notes/spec.md. It also mentioned a separate results patch for "How it was tested", coming after this round. That isn't in the person's list, so I'll ask before it lands.
- I applied it (`git apply --index`), `./test` passed, and I started the `reviewer` on a fix check.

**Files changed:** README.md, DECISIONS.md and notes/spec.md staged, uncommitted; this entry.

**Where it stands:** waiting for the README fix check. The -S question is still open with the person.
