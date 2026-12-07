**Their words:**

yes counting change. if the reviewer still finds gaps in the extensions, mark them open in the spec and settle them when that unit is built, then commit and go to basics.

**What I did:**
- I rewrote extension 2's counting in `notes/spec.md` as approved:
  - a rule counts as having come up when its rule file is read, its cue matches, its guard or moment matches, or a file in its scope is used;
  - rules in context every session (plain `project.md` rules and start-moment rules) are never offered for ending, and the README will say so.
- `./test` passed. I started a fresh reviewer on that change only. It is still running, and I haven't seen its result.

**Files changed:** notes/spec.md

**Where it stands:** not finished: waiting for the fix check. Per their instruction, any extension gaps it finds get marked open in the spec, then I commit, and Basics starts.
