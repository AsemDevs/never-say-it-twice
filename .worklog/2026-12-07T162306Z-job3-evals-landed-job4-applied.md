**Their words:**

(none since the last entry)

**What I did:**

- The fix-check reviewer on the job 3 eval unit reported nothing open. I committed it as `265cacd` (`./test` and the git hooks exit 0) and pushed. CI's `ci` (47864866688) and `check` (47864866720) both succeeded.
- I checked the job 4 patch's checksum against the one the other session sent, and dry-ran it onto `265cacd`. Then I applied it with `git apply --3way`. One file conflicted, `evals/grade.py`, where both units had added graders before the list of graders. I kept both sides whole and registered all three graders.
- The patch carried no docs, so I wrote them from its README:
  - the person's 11 calls and the other session's own decisions into DECISIONS §12, "Built (job 4)";
  - the job 4 grading options into `evals/README.md`;
  - the scenarios, scored runs and known limits into the spec's job 4 section.
- `./test` passed (exit 0). I started one reviewer on the parts no reviewer had seen: the last lesson-code fix, the merge onto moment rules, and my conflict fix. It is still running; I have no result yet.

**Files changed:** the job 4 patch (`solution/hooks/nsit/lessons.py` new, `main.py`, `store.py`, `hooks.json`, `evals/run`, `evals/grade.py`, `evals/lesson_shapes.py`, three templates, three scenarios, tests), plus `DECISIONS.md`, `evals/README.md`, `notes/spec.md`

**Where it stands:** job 3's eval files are done. Job 4 is waiting for its reviewer. Next is the word-list unit ("whenever", "every time", "each time", "have to"), then the job 3 runs.
