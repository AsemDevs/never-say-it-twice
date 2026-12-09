**Their words:** none since the last entry.

**What I did:**
- Stale rename's final `./test` passed every check but the clone's hooks check; no recorded fixture changed.
- Found that slice 3 had landed patch one as 643bb3e. That batch moved the README's detail into `docs/how-it-works.md`, so:
  - patch two needed `--3way` for one DECISIONS hunk; I rebased it onto 643bb3e: same content, sha256 32bc2e26…;
  - I rebased stale rename onto 643bb3e + patch two, moving its two README lines into `docs/how-it-works.md` and keeping slice 3's README: sha256 18b872bf….
- `./test` passed every check but the clone's hooks check on 643bb3e + patch two, and on 643bb3e + patch two + stale rename; no recorded fixture changed.
- Sent both files to slice 3, with the proof, the review history and the escape.
- Escape: the proof-commit fetch on git older than 2.44, in code from 7 Dec that earlier reviews let through, found by my fix check. It is fixed with a regression test. I'm proposing a reviewer.md line to the person.

**Files changed:** this entry. In the shared trials folder: clones `three-stack` and `p2-on-643`, `docs/how-it-works.md` in `three-stack`, and two patch files.

**Where it stands:** done on my side. All three are with slice 3 for landing, behind its own review. Waiting for the person on the reviewer.md line.
