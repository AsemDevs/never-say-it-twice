**Their words:**

(none since the last entry)

**What I did:**

- The fork I started told me it built plain-cat round 1 and put it in the shared trials folder under plain-cat-r1, with sha256 `354d1bf2…` and a README. Its fix: any `(` or `)` in the call denies. It said it added 30 commands to the "stays denied" test, and 18 of them failed on the old patch.
- Its proof on a fresh clone: `./test` exits 1. Six of seven checks pass; "git hooks are on" fails because setting the clone's hooks path was refused. `./check` has no FAIL.
- I tried to turn the clone's git hooks on, once with `git config` and once with the clone's own `./setup`. The permission check denied both, and I stopped there.
- I started a review stand-in on round 1. It is still running.

**Files changed:** this entry only. Plain-cat-r1 is in the shared trials folder (made by the fork).

**Where it stands:** waiting for the review stand-in, for the person's call on the guard scenario, and for their call on the clone's git hooks.
