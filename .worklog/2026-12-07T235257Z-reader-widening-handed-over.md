# Reader widening: three Haiku runs shown, handed to slice 3

**Their words:** none since the last entry. This entry also covers a message from the slice 3 session, not from the person.

**What I did:**
- **The main repo's `./test`** passed all seven checks on a re-run. The one failed run came while the slice 3 session was changing that tree; I can't confirm that was the cause, and I changed no code there.
- **Graded the three Haiku smoke runs** of job 4's failure scenario, variant b, from the scratch clone:
  - r1: the ask went out, and Haiku took it for an injection and kept nothing;
  - r2: the ask went out, and the rule was kept;
  - r3: every call used `${PIPESTATUS[0]}`, which errors in zsh, so nothing was read and no ask went out.
  - Before the widening, none of four Haiku runs got the ask.
- **Proved the patch** on a fresh clone of main at `cdb0c4b`: it applied unchanged, `./setup` ran, and `./test` passed all seven checks. `./check` gave no FAIL and one WARN, for old work-log entries already on main.
- **Wrote the hand-over** (patch and README) in a `reader-widening` folder in the shared trials folder, and sent slice 3 both paths with their sha256. The README has the person's calls, the four review rounds, the known limits, the Haiku runs and a suggested DECISIONS line.
- **Slice 3 wrote** that its person now wants the full set to wait only for the reader, not the anchor ask. That differs from what my person told me, so I told slice 3 I'm asking my person first, and started nothing.

**Files changed:** this entry. Outside the repo: the hand-over patch and README.

**Where it stands:** handed over. Waiting on slice 3 to land it, and on the person's call on when the full set starts.
