**Their words:** add one line to the readme, under network and model calls: what the plugin costs, from the cost run in [removed: the shared trials folder's costrun folder]: about 900 extra input tokens per message once a rule exists, 50 to 80 output tokens when a rule is kept, and one short extra turn only when it asks. no cost figures in dollars

**What I did:**
- Checked the numbers against the cost run's driver script and its eight run summaries (token fields only; I didn't open the cost fields). Each prompt ran once in a fresh session, with the plugin and without it, on Sonnet.
- Input: on the ordinary messages the plugin added about 460 tokens to each model call's input. Per message that was 926 for a two-call message and 1,833 for a three-call one. A third message made an extra model call, so its total can't be compared.
- "Once a rule exists" doesn't hold. The plugin arm's rule files were written at the end of its later runs, after the first two ordinary messages had finished, so those two ran with no rule. The reminder goes out on every message, rule or not.
- Output: the one kept tag in the correction run is about 250 characters, so about 60 output tokens. That's one sample, not a measured 50 to 80. The correction run had one Stop block, the ordinary ones none, which fits "one short extra turn only when it asks".
- Didn't write the line yet: I asked the person which wording to use.
- Slice 3 says batch 3 is pushed as `ec7ca03`, CI green. The README trim is in batch 4 (in review), merged with another session's change to the guards bullet. The person said "land readme split" there; it goes in batch 5, and I'm to rebuild it on batch 4's sha if needed.

**Files changed:** this entry only.

**Where it stands:** waiting for the person's choice of cost wording, and for batch 4's sha to rebuild the split, with the cost line in it.
