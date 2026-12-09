**Their words:** yes reviewer line

**What I did:** I added the approved line to `.claude/agents/reviewer.md` in my clone, not in the main checkout, which slice 3 owns. I merged it into the existing sentence about the scrubber and the secret grep instead of adding a line. The text: "When a change stores or digests any part of the prompt, try a credential the scrubber cuts with no secret word nearby (a URL's user and password), not only prompts that `mentions_secret` catches." Committed in the clone; it goes to slice 3 with the three patches for batch 8.

**Files changed:** `.claude/agents/reviewer.md` in the clone; this entry.

**Where it stands:** waiting for batch 7's sha. Then I apply the patches and this line on it and send them to slice 3.
