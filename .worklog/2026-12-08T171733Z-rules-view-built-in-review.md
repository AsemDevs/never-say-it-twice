**Their words:**

(answer to my question on bare `/rules`: "Rename the skill")

two things for the build. record the fixture on main as it stands just before your patch, not on 6f7dbd6, because the secret fix may land first and change what the hook prints for a line with a secret. and say in the readme section that typing the command closes an open proposal with nothing applied, as any prompt does

yes rules proof runs. also the comments pass that lands before you takes every section mark out of python comments, so write your new docstrings without them

**What I did:**

- Probe (Haiku, two runs, harness smoke, never scored) with a stand-in plugin whose hook only logged its input. Bare `/rules hello` ran the plugin's skill. The prompt hook fired first and got the line as typed. The expansion event fired after it, naming the namespaced skill. I asked the person, and they chose to rename the skill.
- Built in a clone in the shared trials folder (`rules-view/`), on 03ba7ff:
  - the bar fixture (470 entries), recorded on the unchanged hook and stable on a second record;
  - the hook: `/nsit-rules` or `/never-say-it-twice:nsit-rules` at the start of the line starts a new turn, closes the proposal window with nothing applied, removes the prompt note, and reads no word after it;
  - the skill `nsit-rules`, cut from the parked patch, with a line telling Claude to ignore an `ARGUMENTS:` line and a "Kept in:" line;
  - the tests: 13, of which 12 fail with the hook change stashed;
  - the README section (with the person's proposal line), DECISIONS and the manifests. Section marks are out of the new Python text.
- `./test` in the clone: all seven checks passed, twice.
- Two Sonnet proof runs, graded by hand, never scored, in a seeded project (six kept rules, a retired one, a pending proposal shown):
  - `/nsit-rules`: passed. The table was right on all six rows, the retired rule was left out, and the only file change was the closed proposal window.
  - `/nsit-rules yes, and from now on never run npm install here`: passed. The transcript shows Claude got the words as `ARGUMENTS:`. Its table was the same, the proposal was not applied, no rule was kept and no file changed apart from the window. The prompt and Stop hooks printed nothing in both runs.
- Wrote the patch `rules-view-on-03ba7ff.patch` in the shared trials folder (sha256 2a91755e…), applied it in a review clone, and started a general-purpose stand-in review. It is still running.

**Files changed:** this entry. In the shared trials folder: the `rules-view/` clone, `rules-probe/`, `rules-view-proof/`, the patch, and `review-clones/rules-view-r0/`.

**Where it stands:** not finished. Waiting for the review. After it, the patch waits for the comments pass and the README pass to land, then it gets a rebase, a fixture re-record on that main, `./test`, and is sent to slice 3.
