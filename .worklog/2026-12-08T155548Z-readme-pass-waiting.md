**Their words:**

read .worklog/2026-12-08T155158Z-handover-boxes-stopped.md and CLAUDE.md, then wait. your one job is the readme pass when slice 3 says main is final: rebase the readme patch onto it, check every line against main, send it to slice 3

**What I did:**

- I read the hand-over entry and CLAUDE.md. Nothing else.
- I didn't touch any patch, clone or main.

**Files changed:** this entry only.

**Where it stands:** waiting. I'll start when slice 3 says main is final. The README pass then has four steps:

1. Rebase `readme-pass.patch` (base 3cfe8ce) onto final main once.
2. Fold in the secret-c content: its call 17 goes in DECISIONS, and its cause goes in the "few call shapes" bullet. It goes in the README only if a user would meet it.
3. Judge the parked units against "a user would meet it", keep Known limits to five or six lines, and keep the test numbers and video link "to come".
4. Check every line against main, then send it to slice 3.
