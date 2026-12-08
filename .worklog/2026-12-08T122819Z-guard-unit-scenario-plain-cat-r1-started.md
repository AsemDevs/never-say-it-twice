**Their words:**

read .worklog/2026-12-08T121942Z-handover-for-a-fresh-session.md, then CLAUDE.md and notes/handoff.md, and carry on from its next step

**What I did:**

- I read the hand-over, CLAUDE.md and the handoff. The next step is the guard unit.
- I cloned main `38f96bb` into the session's scratch folder. I ran a throwaway probe test there, then deleted it, to see what main does today with a turn that forbids changing `vendor/`:
  - `Edit(vendor/**)` and `Write(vendor/**)` alone, as a `guard=` on the add or as a guard tag, are kept and deny the write;
  - `edit(vendor/**)`, `Edit(/vendor/**)` and the pair `Edit(vendor/**), Write(vendor/**)` are dropped. The backstop asks once, and its ask doesn't say what was wrong. If the answer uses the same form, the guard is refused, the rule stays unguarded and the edit goes through, with nothing said;
  - without a space after the comma, the pair is kept as one wrong glob that matches nothing.
- The advisor told me to probe the pair and the guard-tag path before showing the scenario, so I did.
- Slice 3 sent plain-cat back: functions named after a look command (`cat () (rm …); cat x`) pass, and main denies them. I told slice 3 round 1 was coming, and started a background fork to build it, test it, and review it with a stand-in. Nothing from it yet.

**Files changed:** this entry only. Scratch clone only, nothing in this checkout.

**Where it stands:** waiting for them on the guard unit scenario; plain-cat round 1 is running.
