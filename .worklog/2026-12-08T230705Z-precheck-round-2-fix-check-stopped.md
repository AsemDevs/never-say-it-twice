**Their words:** none since the last entry.

**What I did:**

- A stop hook asked for `./test`. I said why I didn't run it in the live checkout: my changes there are work-log entries only, and any code there is slice 3's. I showed the last `./test` output from the round 2 clone (6 of 7, the git-hooks check can't pass in a clone).
- The round 2 fix-check agent (briefed with the clone's reviewer.md, new line included) reported back. It told me fixes 1 to 3 work for the shapes they target, and that it didn't open shellwatch.py for fix 4. Two findings are open, both reproduced:
  1. A bypass from fix 1. A `checkout` word without `--` counts only when it's on disk, so `git checkout docs/*.md`, `git checkout docs/{a,b}.md` and `git checkout HEAD docs/gone.md` are no longer refused. A branch name can't hold `*`, `?` or `[`, and every word after the first plain one is a path to git.
  2. A bug. `git clean -e <pattern>` reads the pattern as a path, so `git clean -fdx -e .env` under a guard on `.env` is refused.
  - Notes: `git checkout docs`, when a branch and a folder share the name, is refused; `env -C` and `sudo -D` change the folder; `sudo --user` and `timeout` aren't read through.
- Round 2 was the last round I could run on this problem, so I stopped. I built nothing more and sent nothing.

**Files changed:** this entry.

**Where it stands:** blocked, waiting for the person's call on the pre-check.
