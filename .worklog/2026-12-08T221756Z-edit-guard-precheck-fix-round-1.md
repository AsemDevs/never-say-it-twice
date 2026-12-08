**Their words:** none since the last entry.

**What I did:**

- The full-review agent (a general-purpose agent briefed with `reviewer.md` and the person's bar) reported back on the edit-guard pre-check. It told me the following:
  - One bug: `git clean -n` / `--dry-run`, `git rm --cached` and `git restore --staged` on the guarded folder were refused, though none of them change the files.
  - No bypass. It said about 45 plain-write shapes were refused, about 30 read shapes passed, strict own-files mode was unchanged, check guards were unaffected, and the grant flow worked.
  - Notes:
    - four more refused reads: `cp -t /tmp/x <guarded>`, `perl -Mwarnings`, `touch -r <guarded>`, `xargs -I{} touch /tmp/{}`;
    - an unquoted `$(…)` holding a here-document with a `)` in it was misread;
    - a deliberate `xargs` × 1200 crashed the check with too deep a recursion.
- Fix round 1, in the scratch clone. The refused reads in its notes break the person's bar ("a read is never refused"), so I fixed those along with the bug.
  - Tests first: 13 new read cases, plus 11 write cases next to them, which must still be refused, including the xargs crash. I watched 12 fail.
  - Fixes:
    - git dry runs and index-only forms count as reads;
    - with `-t`, only that folder decides;
    - sed and perl in-place flags are read by cluster;
    - `touch -r`/`-d`/`-t` values are skipped;
    - `xargs -I` is read, and xargs layers are handled in a loop;
    - the scanner's `$(…)` end-finder reads quotes and gives up on a here-document inside, so that command goes through to the after-call check.
  - Docstring and DECISIONS updated.
  - `./test` passes 6 of 7 (the git-hooks check can't pass in a clone). The shell-watch tests pass on Python 3.9.6.
- I started a fresh agent, briefed with `reviewer.md`, to fix-check round 1 only. It's still running; I don't have its result.

**Files changed:** this entry. Outside the repo: the scratch clone.

**Where it stands:** fix round 1 of 2 is waiting on its fix check. If it finds anything open, I stop and report.
