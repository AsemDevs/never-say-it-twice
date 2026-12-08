# Spec fix 2 back for a round; results in review

**Their words:** none since the last entry.

**What I did:**
- Scope c record f2cd09a: CI `ci` and `check` both succeeded.
- The `reviewer` on spec fix 2 found line 470 correct, but line 471 has one false claim: a guard tag for the restated rule that gets refused does draw the guard ask (main.py:1045-1046). I took it out and sent it back to the finishing session for round 1, with two notes.
- I applied the results patch (sha256 c55e56d7…) on f2cd09a; it applied cleanly and `./test` passed. I started the `reviewer` on its landing review, asking it to say which numbers can't be traced to committed results.

**Files changed:** README.md and DECISIONS.md staged, uncommitted (results); this entry.

**Where it stands:** waiting for the results review and spec fix 2 round 1. Then the keytool fix, comments pass, kept list command.
