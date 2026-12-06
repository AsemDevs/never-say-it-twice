**Their words:** none since the last entry. The reviewer's report arrived.

**What I did:**

- The reviewer told me it found two bugs:
  - the new "ends with Waiting on you / Next" line contradicted the unit-report bullet, which also said "ends with";
  - `notes/handoff.md` still told the next session to build the replaced word-list fix.

  It also raised five nits, which are recorded, not fixed.
- Fixed both bugs:
  - CLAUDE.md now gives the order in both places: unit report, then Waiting on you, then Next;
  - the handoff's Next step now points to DECISIONS' revised fix and variant f.
- `./test` passed. CI on `c0641e2818bb8733c26a2100654d035cf1563dc4` passed.
- Started the reviewer again (fix round 1). It is still running as I write this.

**Files changed:** CLAUDE.md, notes/handoff.md.

**Where it stands:** not finished. I'm waiting for the reviewer, then I'll commit and ask the person before pushing.
