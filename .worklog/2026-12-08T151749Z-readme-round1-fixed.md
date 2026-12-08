**Their words:**

(none since the last entry)

**What I did:**

- The README review (a general-purpose agent) found six items. It confirmed all numbers and the data-folder table.
- I fixed five:
  - the session note's digests are of the raw words, not scrubbed ones; the README now says so in the table and in Secrets;
  - DECISIONS' new list sat inside a table, so I moved it after the table;
  - the "§5" pointer was wrong, so the tag-edge exceptions are now written out in the list, and the README's tag limit points to them;
  - four DECISIONS lines that said a limit is in the README are updated;
  - the data-folder heading now matches the two files that are removed.
- The sixth, Extensions, needs no change: the person chose those four in their README bars.
- The reversal-wording limit is already right in DECISIONS (since 8 Dec, kept beside the line).
- Clone ./test passes except the clone's git-hooks check; main is still 3cfe8ce.
- Started a general-purpose fix check.

**Files changed:** this entry only in this checkout. In the readme clone: README.md and DECISIONS.md.

**Where it stands:** waiting for the README fix check. Then it goes to slice 3 for landing, before the 20:00 freeze.
