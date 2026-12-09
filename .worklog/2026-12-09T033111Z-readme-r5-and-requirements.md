**Their words:**
no follow-ups now, readme and requirements only

**What I did:**
- Read this as: work only on the README tidy and the requirements unit; park the eval rerun, the nominate docstring, the "setup not template" word and the S04B rename.
- README tidy r5, in the 44763fe clone:
  - the guards limit now uses the wording I proposed ("usually told … only after it runs, with exceptions … listed in DECISIONS");
  - DECISIONS has a new sub-bullet, *mine*, for the empty-folder case. It points to the background and 2 s limits already recorded there.
  - ./test passed except the fresh-clone git hooks check. I wrote readme-tidy-r5-on-44763fe.patch, which applies to main (a459ba5).
- Requirements unit: rebuilt on main plus r5 in a new clone, with the 2.1.288 minimum, the without-git clauses, the ruff line and the DECISIONS versions entry. ./test passed the same way, and the README is 126 lines. I wrote the diff on top of r5 to the shared trials folder.
- Started two fix-check agents, one on r5's guards change and one on the requirements fix; neither result is in yet.

**Files changed:** none here except this entry; README.md and DECISIONS.md in two scratchpad clones.

**Where it stands:** both in fix checks. They go to slice 3 once those report nothing open: r5 first, then the requirements on top.
