**Their words:**

from now: review your units in your own clone with a general agent on the reviewer rules. don't start the reviewer agent in the main checkout, slice 3's landing review is the real one

**What I did:**

- I noted their call. My units are reviewed in my own clone by a general-purpose agent briefed with the reviewer rules. I never start the `reviewer` agent here. Slice 3's landing review is the real one.
- The plain-cat round 1 stand-in already works this way: it is a general-purpose agent, probing only in the scratch clone. It is still running.
- Earlier, the Stop hook asked for `./test` because its own `git add` in the live checkout exited 128. I didn't run `./test` there; it holds slice 3's staged work.

**Files changed:** this entry only.

**Where it stands:** waiting for the plain-cat round 1 stand-in. Also waiting for them on the guard scenario and the clone's git hooks.
