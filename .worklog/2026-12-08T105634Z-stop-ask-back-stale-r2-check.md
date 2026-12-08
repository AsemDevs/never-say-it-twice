**Their words:**

(none since the last entry)

**What I did:**

- The stop-ask landing reviewer found one bug, by reading. In a flagged turn, a broken tag in an earlier message (an unquoted attribute, a self-closing end, a bare `<nsit>`) no longer counts as tried. It is dropped with no ask, where main asked again. That contradicts the new README and DECISIONS text.
  - Its notes: DECISIONS line 165 still promises the old "forgotten tag" block; nothing tests a well-formed earlier tag in a flagged turn; the README's "no tag at all isn't asked again" reads as absolute next to the job 5 twice ask.
  - It also found an older gap that main has too: an unflagged turn drops a broken earlier tag silently.
- I stashed the patch with my README bullet and sent it back to the job 4 session for round 2, with the scenario and a regression-test request. I asked that session to fix the older gap in the same change or say so, so I can record it as a known limit.
- I applied stale-half-lines round 2 (sha f7f923f5…, clean on `be6ffee`). `./test` passed. I started its fix check; it is still running.

**Files changed:** none committed. Uncommitted: stale-half-lines round 2.

**Where it stands:** waiting for the stale-half-lines fix check. Queue: stale-half-lines round 2, the handoff rewrite, spec boxes, then stop-ask round 2 when it arrives.
