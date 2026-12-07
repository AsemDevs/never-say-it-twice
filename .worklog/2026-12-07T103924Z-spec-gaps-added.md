**Their words:**

read notes/handoff.md and the spec. i went through the spec against the brief and a few things are missing. add them before job 3, re-estimate, and show me. nothing gets cut.
- basics first: readme, manifests and a clean ./check before the remaining jobs. another session "basics: readme draft" is drafting the readme
- job 2 should also catch stale lines in a hand written CLAUDE.md, not only our own rules
- a retired rule has to stop blocking
- job 3: the brief says folder, task or moment, we only cover folder
- there's no extensions section
- finishing has no hand in steps: public repo, video, submitting
- yes, job 4's scenario covers variant d too

**What I did:**
- I read the handoff, the spec, the brief (the current README) and DECISIONS, ran `./check` (2 FAIL: the README, and the secret scan now flags four files, the handoff among them), and read how a guard finds its rule in `main.py` and `store.py`: a guard whose rule is gone from the rule files already blocks nothing.
- The advisor reviewed my plan before I wrote anything; a second call at the end failed because it was overloaded.
- I revised `notes/spec.md`, and only that file:
  - a list of the DECISIONS overrides to record;
  - a Basics unit first. I leave the README to the other session;
  - job 2: stale backticked paths and commands in a hand-written CLAUDE.md, shown at session start until job 5 makes them proposals, plus a proposed variant d;
  - job 4: a shared retire path, with a table of every way a rule ends and what stops blocking;
  - job 3: task cues and moments, plus proposed variants d and e and a proposed change to b's pass line;
  - an Extensions section with all four ideas. The replay needs the person's call because of the no-model-calls rule;
  - Finishing without the moved items;
  - a Hand-in section;
  - new estimates: about 26.5 h against about 45 h to the deadline.
- I recorded the person's words that job 4's yes covers variant d.
- No reviewer and no commit yet: the person asked to see it first.

**Files changed:** notes/spec.md

**Where it stands:** waiting for them: the spec revision needs their review, the new variants and the §1 change need their approval, and the replay extension and who commits the README are their calls.
