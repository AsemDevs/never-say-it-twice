**Their words:** none since the last entry.

**What I did:**
- The reviewer on the counting change said both earlier gaps are closed. It found one more bug and three nits, all in extension 2:
  - a guarded `project.md` rule that is kept to never trips its guard, so it would be offered for ending;
  - one read of a shared task file may count every task rule in it;
  - the §12 override line doesn't name the rules that are never offered;
  - it's unclear which tools count as using a file in scope.
- Following the person's instruction, I listed all four in the spec under extension 2, as open items to settle when that unit is built.
- `./test` passed.
- The commit gate needs a reviewer to pass the tree, so I started a fresh reviewer. Its brief quotes the person's call and asks it to check only that the open list is accurate. It is still running, and I haven't seen its result.

**Files changed:** notes/spec.md

**Where it stands:** not finished: waiting for the reviewer. Then the commit, a push on their approval, and Basics.
