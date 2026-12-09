**Their words:**
(/goal clear: no goal set)
the failed scope c runs show claude forgot the tag at the end of a long reply, and the stop hook saw it: nominated turn, no tag, not asked. so drop the extra reminder line, keep its correction detector, and use it at stop: when the message read like a correction, the turn changed files and no tag came, ask once, tag it or say no rule. like job 4's ask. failing test first, then the same run set and the same gate

the moment the stop ask patch is built, send it to audit for review while your runs go, not after. slice 3 only lands it if the gate passes

**What I did:**
- The job 4 session sent a round 2 of its lesson-folder patch, touching only how a skipped `cd`'s folder is worked out. None of the 6 round-1 runs started a call with `cd`, so I told it no rerun is needed.
- Diagnosis agents reported:
  - **Scope c:** the plugin's inputs were identical in passing and failing runs. Sonnet did the edit and ended with no tag in 5 of 18 runs. The secret in variant c isn't the cause (other secret-bearing corrections tagged 12 of 12), and the correction note made no measurable difference.
  - **Expiry c and e:** each failure came from an anchor on the code the correction had just changed (`shop/orders.py::/legacy/orders/`). The harness restores that file, so the rule was retired at the next session start. The anchor was written on the one prompt that got the note (2 of 4 note runs, 0 of 12 without). Possibly the note's doing, not proven. The plugin accepts such an anchor, and in e it overrode a correct branch end.
- Built the stop ask in the clone, back on main's code (6ec3fab): the correction note and its test edits are gone.
  - Wrote two tests in test_plugin_hooks.py Stop first. The ask test failed on main's code.
  - `_mark_changed` now sets the turn's `.changed` mark on every file tool call (the stop moment still needs a stop rule).
  - `_no_tag` now asks once, with the existing no_tag_ask, when a nominated turn changed files and the reply tried no tag.
  - Updated DECISIONS (an "except when the turn changed files" sub-bullet, and the Backstop line) and docs/how-it-works.md step 1.
  - ./test passed except the fresh-clone git hooks check.
- Started the run set, 4 at a time, scope c first: scope c 6 times and every other scored variant once. That is 28 Sonnet runs.
- Wrote stop-ask-r1-on-6ec3fab.patch. It applies to main (now 4f14587, with job 4's lesson folder). I sent it with its sha256 to the audit session for review while the runs go, with the gate and the points to check.

**Files changed:** none here except this entry; code, tests and docs in a scratchpad clone, and the patch in the shared trials folder.

**Where it stands:** the runs and the audit review are going. Slice 3 lands the patch only if the gate passes.
