**Their words:** none since the last entry (the stop hook asked again; I said `./test` isn't run in this checkout because the person said never to run it here).

**What I did:**
- The clone's `./test` on the final tree passed everything but the git-hooks check, which fails in any fresh clone.
- I wrote the patch (`readme-limits/readme-limits-r3-on-589dfce.patch` in the shared trials folder; README.md and solution/LICENSE). It applies cleanly to main's HEAD `589dfce`, but this checkout has a landing in progress by slice 3, with README staged (the extensions table, and a code patch that rewrites the scrubber limit and adds a Haiku limit). In a test clone, my patch conflicts with that staged README: my two bullets sit next to the rewritten scrubber bullet.
- So I'm holding it. I told slice 3 it's reviewed but held, that the person still has to give their own word there, and that I'll rebuild it on the new main once its landing is pushed. I asked it for that sha.

**Files changed:** the patch file in the shared trials folder (not sent); this entry.

**Where it stands:** waiting: slice 3's current landing to push, then I rebuild, rerun `./test` and send the path and sha. The person's word in slice 3's session is needed for all three of my patches.
