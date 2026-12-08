# Unit 2 sent; units 1, 3, 4 reviewed and fixing; unit 5 started; a question on unit 3

**Their words:** "yes record the prompt fixture again for the rule id unit" and "yes record bar units 2 and 3. allow is not naming"

**What I did:**
- Unit 2 (rule ids):
  - I recorded the bar fixture again (4 entries) and `./test` passed except the git-hooks check;
  - I sent the patch to slice 3 (sha256 1bd72437…);
  - slice 3 replied it has asked the person for "land rule ids" and queues it in its batch 2.
- Unit 5 ("allow is not naming"): I started a fork to build it on top of unit 2's patch in its own clone.
- Unit 4 (brace cap):
  - its review found 1 bypass: a stored over-cap guard was dropped on read and blocked nothing;
  - I fixed it in the clone: the cap applies only when a guard is kept, and the read path accepts the guard and matches every path;
  - I also capped depth (8) and length (1,000) and fixed the grade.py comment;
  - a regression test through the real PreToolUse hook fails on the original patch and passes now; `./test` passes except the git-hooks check;
  - a fresh agent is checking only the fixes.
- Unit 1 (state rebuild):
  - its review found nothing open;
  - for its note that the "lost" list was incomplete, I completed it in the README, DECISIONS and the told line; DECISIONS also records the two other notes as known limits;
  - its `./test` is running.
- Unit 3 (notes and marks):
  - its review found 2 bugs: a secret prompt turned the person's two-command rule into a lesson; a notes folder that is a link had its target's old files deleted;
  - I fixed the link bug with no-follow opens on one handle, and took the note: a session is judged by its newest note, and lock files are never removed;
  - my first fix for the lesson bug (no marks means never a lesson) broke an existing test: a failed keytool command in a prompt that mentions a password no longer becomes a lesson, which job 4's secret variant relies on. That needs the person's call, and I haven't recorded unit 3's fixture yet.

**Files changed:** this entry. Outside the repo: the unit clones.

**Where it stands:**
- unit 2: with slice 3;
- unit 5: building;
- unit 4: fix check running;
- unit 1: `./test` running;
- unit 3: waiting for the person's call on the lesson bug.
- Fix rounds: units 3 and 4 are in round 1.
