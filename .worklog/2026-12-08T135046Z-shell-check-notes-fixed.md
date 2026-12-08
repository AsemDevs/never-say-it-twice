**Their words:**

(none since the last entry)

**What I did:**

- The shell check's fix check (a general-purpose agent) reported nothing open, with two notes.
- I fixed both notes in my clone, tests first:
  - Note 1 was a regression from my symlink change: a guarded folder or file that is itself a link was listed as one entry, so writes through it went untold. It is now read through the link.
  - Note 2: an `allow` starting with `*` is now refused.
- The note's other case, a prompt that names the tool only to forbid it, is listed as a known limit in DECISIONS: it needs Claude to write a wrong `allow` against the words.
- Clone ./test passes except the clone's git-hooks check.
- Started a small general-purpose fix check on just these two changes.

**Files changed:** this entry only in this checkout. In the clone: nsit/shellwatch.py, main.py, DECISIONS.md, tests/test_plugin_shell_watch.py.

**Where it stands:** waiting for that fix check. Then the shell check goes to whichever session takes over landing.
