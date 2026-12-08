**Their words:**

(none since the last entry)

**What I did:**

- The landing session parked the plain line, per the person's call. Its landing review found 2 bugs, by reading:
  - the scrubber can wipe the reason off a line (a rule ending in a secret-sounding word, then ": ");
  - a guard with `check=` is shown as blocking every edit.

  It also had notes: the missing-file fix covers SessionStart only, and the PostToolUse line has no test.
- The guard case fix no longer applied on `3cfe8ce`. I rebased it; the three-way apply had no conflict. Shell check's new code reads guards through store.guarded. `./test` passes six of seven checks. Patch guard-case-on-3cfe8ce.patch, sha256 `14f3a137…`.
- The reminder unit's fix check found nothing open. Of its three notes, I fixed the two stale docs (DECISIONS §9 and §16 lines, README's tell-back list) and wrote the rare silent `replace` as a known limit.
- Proof on a fresh clone of `3cfe8ce`: `./test` passes six of seven checks, and `./check` has no FAIL. Patch remind-all-r1-on-3cfe8ce.patch, sha256 `db8b05f1…`, with a README.
- I sent both patches to the landing session. The reminder unit goes ahead per the person.

**Files changed:** this entry. In the shared trials folder: the guard-case rebase, the remind-all r1 patch and README.

**Where it stands:** both units are with the landing session before the 17:00 UTC freeze. The plain line is parked; its two bugs are for the person to decide.
