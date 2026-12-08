**Their words:**

send it with these as limits. the two leaks go into the colon passphrases unit, same code, one round. shell check first

**What I did:**

- **Spoken secrets.**
  - Rebased the whole patch onto main a6ab55b in my clone. Pinned the two leaks as known limits in `KnownGaps` and a store test, with their exact shapes in DECISIONS and one user-level README line.
  - Clone `./test` passed except "git hooks are on", the expected clone fail. `./check` had no FAIL.
  - Sent it to slice 3 as spoken-secrets-r1.patch in the trials folder's reminder-fix folder, sha-256 05f6079abfb83bb9aca522a558416bd675afb13122cab522c7351aa07977b89f.
  - Slice 3's landing review then found two new open items, by reading: one-word passwords read as prose kept (butterfly, ADMIN, secret, a curly apostrophe), and "set the password to expire …" cut. It said a third round or listing them is the people's call, and that its session is being cleared.
- **The shell check, built in my clone, tests first.**
  - New `nsit/shellwatch.py`: before each Bash call the hook lists the files under each path guard into the session's data folder, and after the call (PostToolUse or PostToolUseFailure) it lists again and tells Claude what was added, changed or removed.
  - A rule's `allow="Bash(…)"` lets that tool write there, but only as one plain command.
  - With no tool named, Claude is asked to undo only what it wrote by hand and to leave generated files, as the person asked.
  - `nsit allow` lets one shell write through.
  - The guard ask names `allow`. DECISIONS and README are updated.
  - 16 new tests. Clone `./test` passes except the clone's git-hooks check.
- Started a general-purpose agent on the reviewer rules to review the shell check in my clone, per the person's call. It's running.

**Files changed:** this entry only in this checkout. In the clone: nsit/shellwatch.py (new), main.py, store.py, tags.py, nominate.py, DECISIONS.md, README.md, tests/test_plugin_shell_watch.py (new), tests/test_plugin_guards.py.

**Where it stands:** two things open.
- The shell check waits for its review.
- Spoken secrets waits for the person: a third round, or list the new shapes too.
