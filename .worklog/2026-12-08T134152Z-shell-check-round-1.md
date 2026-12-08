**Their words:**

(none since the last entry)

**What I did:**

- The general-purpose reviewer of the shell check reported two bugs, one bypass and three notes, reproduced with its own scripts:
  - a check guard was watched as a full guard, and a formatter run used up an `nsit allow` grant;
  - a `**/*.sql` guard hid every other guard's folder;
  - raw file names were written into the session's data folder;
  - notes: `allow` was kept on Claude's word alone, a trailing line break made a run "mixed", and size plus modification time missed `cp -p`, as did symlinks.
- Fix round 1 in my clone, tests first:
  - check guards aren't watched;
  - every glob's folder is walked;
  - names go to disk only as digests, so a removed file is counted, not named;
  - `allow` is kept only when the prompt names the command, whole or without its first word;
  - the command is trimmed before the plain check;
  - the status-change time is compared, and symlinks are listed.
- Updated DECISIONS and README. Clone ./test passes except the clone's git-hooks check.
- Started a general-purpose agent on the reviewer rules for the fix check.

**Files changed:** this entry only in this checkout. In the clone: nsit/shellwatch.py, main.py, DECISIONS.md, README.md, tests/test_plugin_shell_watch.py.

**Where it stands:** waiting for the fix check. Fix rounds so far: 1.
