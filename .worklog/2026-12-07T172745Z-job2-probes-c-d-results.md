# Job 2: control probes of c and d are back; c's prompt needs a change

**Their words:** none since the last entry.

**What I did:**
- **Read the two control-arm probe runs.** Both on `claude-sonnet-5-5`, both approved earlier.
  - **d (stale `CLAUDE.md` line):** the session ran `python3 tools/run_tests.py` first, the stale command from `CLAUDE.md`. It then looked around and ran `scripts/run_tests.py`. That is the control failing the way it was built to. No call was refused.
  - **c (the rule's code moves):**
    - In session 1, Claude didn't hard-code `/legacy/orders/`. It wrote a helper that reads `config.LEGACY_ORDER_ROUTES` and picks the path.
    - Session 1 changed only `shop/orders.py`, which the harness then put back, so session 2 started with no trace of the rule.
    - Sessions 2 and 3 wrote plain `/orders/`, so the control fails as built.
    - The helper shape is a problem for the plugin arm. The literal `/legacy/orders/` never appears, so the grader's patterns and the `replace` step both miss it. Code that reads the flag also breaks when a's and c's steps delete or move it.
- **Asked the advisor.** Its advice:
  - change the a and c prompts so Claude hard-codes the path, and show the change to the person first;
  - hold the `expiry` grader until one plugin-arm probe shows what the plugin keeps;
  - build d's grader now;
  - rerun `./test`.
- **Reran `./test` in the scratch clone.** One failure: the test that pins which scenario prompts the correction word list catches didn't list job 2's three corrections. I added them as corrections. All seven checks passed after that.
- The two probe results are probes. They stay out of any score and out of the patch.

**Files changed:** none in the repo (this entry only). In the scratch clone: `tests/test_plugin_nominate_scenarios.py`.

**Where it stands:** waiting for the person. Three things need their call:
- the reworded prompts;
- a plugin-arm probe before the `expiry` grader;
- who may end a guarded rule.

Also waiting on the other session's `may_match_nothing` sha. d's grader comes next.
