# Four small units started in parallel

**Their words:** "next, small units, a failing test first for each, patch and sha to slice 3. one: a broken state.json is moved aside and every guard, end and anchor is lost without a word, though the readme says it is rebuilt; log it, say it at the next start, and make the readme true. two: a word like \"Cloudflare R2\" in my prompt counts as naming rule r2, so a guard can end by accident; only count an id that stands as an id. three: old session notes are never deleted, and prompt marks are written even for a prompt that mentions a secret; clean old notes and write no marks then. four: brace expansion in a guard has no cap and can time out a hook; cap it"

**What I did:**
- Slice 3 told me it has the folder-change patch and asked the person in its own session for "land folder change"; it queues after the job 2 fixes.
- Main is at ab933b1.
- I started four forks of this session in the background, one per unit, each in its own fresh scratch clone. Each is to write the failing test first, make the fix with a DECISIONS line, run `./test`, show that the test fails without the fix, and save a patch to the shared trials folder. They don't commit, log or message slice 3.

**Files changed:** this entry.

**Where it stands:** waiting for the four forks. Then each unit gets a review (a general agent with the reviewer rules), and each patch with nothing open goes to slice 3 with its sha256.
