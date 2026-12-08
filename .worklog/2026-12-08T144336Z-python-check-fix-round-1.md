# Python check: fix round 1, fix check running

**Their words:** none since the last entry.

**What I did:**
- **The stop hook asked for `./test`.** I didn't run it in the main checkout, at slice 3's request, and said so. I changed only work-log entries there.
- **The Python check review agent reported one bug:** a `python3` wrapper whose hanging child outlives the killed process kept the version check's `$( … )` pipe open, so every hook ran past the limit and timed out. Its notes:
  - a sitecustomize could print into the version;
  - no test covered that hang shape.
- **Fix round 1:**
  - I wrote failing regression tests first: a hang without `exec`, and a child left holding stdout;
  - the check now writes its version to a `mktemp` file, read back with the `read` builtin and removed afterwards;
  - `-S` keeps a sitecustomize out;
  - I updated DECISIONS;
  - the clone's `./test` passed.
- **Started a fresh general agent** to check the fix only.

**Files changed:** this entry. Outside the repo: the scratch clone.

**Where it stands:** waiting for the fix check.
