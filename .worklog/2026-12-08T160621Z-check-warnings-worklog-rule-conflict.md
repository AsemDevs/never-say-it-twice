# ./check's work-log warnings: patch not prepared, the work-log rule forbids it

**Their words:** "while you wait: ./check warns that seven work log entries hold a personal path or an email. they are harmless, five name /Users/Shared, one a made up /home/u/proj path, one an example.invalid address, but i want ./check clean. prepare a docs only patch for slice 3 that rewords just those spots. no code"

**What I did:**
- **Found the flagged spots** by running `./check`'s own two patterns over `.worklog/` with grep. It is now eight entries, not seven: one written since by another session also names /Users/Shared.
  - Four of them are in "Their words", the person's own messages copied exactly.
  - One is a made-up `/home/u/proj` path, one is an `example.invalid` address, and two are /Users/Shared paths in "What I did".
- **Didn't prepare the patch.** The work-log block in CLAUDE.md says "Only ever add a new file: never open, change or delete an earlier entry", and "Their words" must be copied exactly. `./check`'s own hint says to replace such text with [removed]. The two rules conflict, so I asked the person which wins.

**Files changed:** this entry.

**Where it stands:** waiting for the person's choice.
