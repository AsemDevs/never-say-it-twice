# Folder change: fix check clean, Sonnet runs going

**Their words:** none since the last entry. The fix-check agent reported.

**What I did:**
- The fix check (a fresh general agent, reviewer rules, in my clone) found nothing open: all three round 1 fixes are confirmed by probes, and the end ask's text is byte-identical to main's when nothing was widened. Two notes:
  - fix 1 works per file, so a rule already kept for a file because the words named it stops a later, different rule for that file from being widened (stated in DECISIONS);
  - an end ask answered with `add` instead of `replace` loses its `until`.
- I started the 24 Sonnet runs the person approved: expiry a, b, c and e and job 3 scope a, b, c and d, three each, on the reviewed code (it also carries the quote refusal).

**Files changed:** this entry.

**Where it stands:** waiting for the Sonnet runs. Then the patch goes to slice 3. Fix rounds: 1.
