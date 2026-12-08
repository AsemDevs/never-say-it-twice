**Their words:**

(none since the last entry)

**What I did:**

- Slice 3's landing review of the shell check found one bug: a brace guard (`{.github/workflows,.claude}/**`) or `**/node_modules/**` walked the project, which skips `.claude` and `node_modules`, so writes there went untold. It also gave three notes.
- Fixed in my clone, tests first:
  - braces are expanded before finding each glob's folder;
  - a skipped folder a glob names is walked;
  - an incomplete listing before the call isn't listed again (the cost note).
- Recorded the other two notes in DECISIONS as design points: writes that aren't the command's get blamed on it, and an `nsit allow` for a denied Edit is used up by the first shell write under that rule.
- Clone ./test passes except the clone's git-hooks check.
- Sent shell-check-r3.patch to slice 3, sha-256 61aecd4f3e916725086d2c74f8642b91453ee3a857082e7642adbceaa7cf8da0, base 0e41a34. It is the last round on this problem.

**Files changed:** this entry only in this checkout. In the clone: shellwatch.py, main.py, DECISIONS.md, tests/test_plugin_shell_watch.py.

**Where it stands:**
- Shell check r3 is with slice 3 for its fix check.
- The said line is in slice 3's landing review.
- The colon unit waits on the person's scope call: "colon: clear values only" or "colon: cut plain passphrases too".
