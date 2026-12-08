**Their words:**

(none since the last entry)

**What I did:**

- The plain-line fix check on round 1 reported nothing open, with two notes. I wrote them into DECISIONS.md as known limits.
- I built the one replace line the person asked for, tests first (one failure before): "kept r2 in …, replacing r1" in place of two lines.
- Slice 3's landing session told me guard-forms r2 landed as `893e5bc`, CI green. It passed on three notes from its fix check for the person to decide:
  - a space before the second tool's `(` gets through in more shapes than DECISIONS says;
  - a leading-`/` path whose first folder isn't on this machine (a container's `/app/…`) is kept as `app/…`, where main refused it;
  - `_JOINED` ignores case, so a path such as `app/(shop)/task(x)/**` is refused. A guard or moment stored before the unit and holding that shape stops working; for a moment it crashes, logged, with no moment fired.
- I rebased the plain line onto `893e5bc`. The guard-tag loop conflicted; I merged it by hand to keep both units' behaviour. I added a screen line for a guard dropped from an add (the guard unit's new branch); its test was written with the code, not before.
- Proof on a fresh clone of `893e5bc`: `./test` passes six of seven checks (git hooks can't be on in a clone), and `./check` has no FAIL.
- I wrote the README and sent plain-line-r2-on-893e5bc.patch (sha256 `1629a0c2…`) to the landing session, with the person's "park it" call.

**Files changed:** this entry. In scratch clones: the plain-line code, tests and DECISIONS. In the shared trials folder: the plain-line patches and README.

**Where it stands:** plain line is with the landing session; it is parked if its review finds anything. The guard-forms notes are waiting for the person.
