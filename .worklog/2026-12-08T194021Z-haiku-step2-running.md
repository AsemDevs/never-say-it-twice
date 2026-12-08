# Haiku goal: step 1 results in, step 2 runs going

**Their words:** none since the last entry. Step 1's background runs finished.

**What I did:**
- Step 1's 8 Haiku runs finished (expiry a, b, c and e, two each). Every run kept the rule for `shop/orders.py` alone. Behaviour passed in 2 of 8 (b run 1, c run 2), and kept passed in 7 of 8.
- I found why the single-file ask rarely fired. In 7 of 8 runs Haiku's first tag was refused, so the rule was kept on the retry. The ask never fires after such a block, so it fired once (a run 1), and Haiku still kept `shop/orders.py` there.
- The quote refusal fired once (e run 1). Haiku resent the tag with single quotes and the rule was kept. That run's kept check failed for another reason: Haiku's anchor line vanished when the harness put orders.py back, so the rule ended by its anchor, not by the merge.
- Step 2: I added one sentence to the task-rule pointer in the clone's store.py ("Each is only for the work it names: other work stays as it would be without it."). `./test` in the clone: code checks pass; only the git-hooks check fails, as before. I started scope b and expiry a on Haiku, two each.

**Files changed:** this entry. In the scratch clone: store.py.

**Where it stands:** not finished. I'm waiting for step 2's runs, then the table.
