**Their words:**

read .worklog/2026-12-08T115704Z-handover-for-a-fresh-session.md, then CLAUDE.md and notes/handoff.md, and carry on from its next step

next unit, before the readme: a shell write still gets past a folder block. i blocked prisma/migrations, then claude made the migration file with mkdir and cat, and nothing stopped it. reading the command text failed five reviews, so don't go that way. check what changed in the blocked folder after the shell call and tell claude right then. prisma migrate dev also writes there and that one is fine, so tell me how you'd tell them apart before you build

**What I did:**

I read the handover, CLAUDE.md and the handoff, then started the colon-passphrase unit. I checked both patch checksums against the handover (they match), made a clone in my scratchpad with the spoken-secrets patch on 70165b5, and read the scrubber. I asked the advisor, who said to pin code and env-then-command lines as kept, to score passphrases word by word, and to keep the tight `=` case as a known limit unless I can tell it apart.

I started a general-purpose helper to write a blind set of 60 passphrase lines and 80 lines with no secret, into a colon-blind folder in the shared trials folder. It doesn't see the code. It's still running, so I don't know what it wrote yet.

Slice 3 (the other session) sent the spoken-secrets patch back: three bugs and two groups of leaks, round 1, to be sent again on main 01db7de. I applied the patch to 01db7de in a second branch of my clone, with no fixes yet.

For the person's new unit, I read how folder blocks and the hooks work today, and proposed a design without building it: compare the blocked folders before and after each shell call, and tell Claude at once. A `Bash(...)` exception on the rule tells `prisma migrate dev` apart, and only a plain single command can use it. I asked for the order of the three units, and which spoken-secrets leaks to fix.

**Files changed:** this entry only. Outside the repo: two branches in a scratchpad clone, with nothing committed beyond a local base commit of the spoken-secrets patch.

**Where it stands:** waiting for the person: the shell-check design, the order of units, and which spoken-secrets leaks to fix. The blind-set helper is still running.
