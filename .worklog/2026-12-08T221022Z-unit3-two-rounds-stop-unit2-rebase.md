# Unit 3 stopped after two rounds; units 2 and 5 rebasing onto the new main

**Their words:** none since the last entry. Unit 5's review and unit 3's fix check reported.

**What I did:**
- Unit 5 (allow is not naming):
  - its review found nothing open. Every form the grant accepts no longer names the rule, and a separate mention still does; the new tests fail without the change;
  - its notes: shapes that look like a grant but aren't one (`nsit allow r1 r2`, a backticked id, `/nsit allow r1`) still name the id; a CRLF line, or the deny message's own text copied with its backticks, isn't a grant (as on main).
- Main moved to 1a92846 (slice 3's batch with the refused-end tell-back). Unit 2 no longer applied. In a fresh clone I applied it three-way and kept both sides in DECISIONS, README and lessons.py. I took main's bar fixture and recorded it again (the same 4 entries change), and started `./test`. Unit 5 goes on top next.
- Unit 3's fix check: the round 1 fixes hold. It found 2 bugs:
  - a secret in backticks, cut by the scrubber, shifts the backtick pairing, so a two-command rule became a lesson again (reproduced end to end);
  - a secret with no mention word (`curl -u admin:hunter2`, a postgres URL, a Bearer token) is still digested from the raw text, unchanged from main.
- That's two rounds on the same problem, so I stopped and reported to the person with a proposed third round: digests from the scrubbed text for every prompt, and backticked spans from the raw prompt, dropping any span the scrubber changes.

**Files changed:** this entry. Outside the repo: the rebase clone.

**Where it stands:**
- unit 3: waiting for the person ("third round marks", "land unit 3 with limit" or "split unit 3");
- units 2 and 5: being rebased, `./test` running;
- unit 6: building;
- units 1 and 4: with slice 3.
- Fix rounds: unit 3 has had 2.
