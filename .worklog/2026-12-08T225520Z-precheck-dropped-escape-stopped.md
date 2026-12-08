**Their words:** none since the last entry.

**What I did:**

- Slice 3 told me by message that the person approved the anchor and run.sh patches for its batch 5.
- Then slice 3 told me the edit-guard pre-check feature was dropped from batch 4. Its landing review found a bug: `checkout` is counted as a git changer and every non-option word is read as a path. So under `Edit(docs/**)`, `git checkout -b docs/update-readme` and `git checkout docs/fix-typo` are refused, as is `git checkout main` run from inside the guarded folder. Its notes:
  - `rsync -t` and `cp -rt` copy-outs are refused, unpinned;
  - `if`/`elif`/`while`/`until` aren't dropped as wrappers and `sudo -u`'s value isn't skipped, so `if rm -rf prisma/migrations/x; then …` gets past;
  - shellwatch.py's docstring still says the command is never read.
- It said the refactor patch stays in the rebuilt batch 4, with the anchor and run.sh patches. A fixed feature has to be built on batch 4's sha once that's pushed.
- This is an escape: my unit review and its fix check both passed it. It is also the second time a git command that writes nothing was refused (round 0 found `clean -n`, `rm --cached` and `restore --staged`). That makes two failed rounds on the same problem, so I stopped and built nothing. I'm reporting to the person with a proposed fix and a proposed reviewer.md line.

**Files changed:** this entry.

**Where it stands:** blocked, waiting for the person's call on the pre-check fix and the reviewer line. Batch 4's sha isn't pushed yet in any case.
