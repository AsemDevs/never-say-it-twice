**Their words:**

(none since the last entry)

**What I did:**

- The plain-line suite passed: 1105 tests OK. I added the design to DECISIONS.md §4 and fixed one ruff finding. `./test` in the clone passes six of seven checks.
- I wrote the patch (plain-line/plain-line.patch in the shared trials folder, sha256 `009405f1…`) and started a general-purpose review stand-in in my clone. It is still running.
- Screen run (the person's "yes screen run"):
  - I applied the patch to a fresh clone of `a6ab55b` and made a small throwaway project in the trials folder.
  - I drove `./try-plugin` with `--model claude-sonnet-5-5` in tmux, five turns, then a fresh session after removing `LEGACY_ORDER_ROUTES` from the config.
  - Lines on screen:
    - "kept r1 in …shop-orders-py.md";
    - "ended r1 … (replaced by r2)" and "kept r2", after the plugin's anchor ask;
    - nothing on the question turn;
    - "kept r3 in …tasks.md … (blocks `make deploy*`)";
    - "r3 not ended, it still applies … only a prompt that names its id ends it";
    - "ended r3 … (you said it ended)";
    - in the fresh session, "SessionStart:startup says: … ended r2 … (`LEGACY_ORDER_ROUTES = True` no longer in code)".
  - The fresh session's task turn showed no line and no word about a missing rule file. That is one run with the fix, with no run without it to compare.
  - The screens are saved as screen-session-1.txt and screen-session-2.txt in the plain-line folder of the shared trials folder.

**Files changed:** this entry. In the scratch clone: DECISIONS.md, test_plugin_screen.py. In the shared trials folder: the plain-line patch, the screen captures and the trial project.

**Where it stands:** not finished. Waiting for the review stand-in; then the README and the hand-off to the landing session.
