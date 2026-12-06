# Unit 5: slice 1's plugin arm passes 3 of 3; control rerun fails 3 of 3

**Their words:**

> yes run a. keep the harness exactly as it is now for all the runs, then after a, b and c rerun control a, b and c on the same harness so both arms match. the observer hook goes in the cleanup after

**What I did:**

- **Plugin arm.** On the unchanged harness (`b7f8294`), I ran variants a, b and c with the plugin on `claude-sonnet-5-5` and graded each. All three pass, all valid, leak scan clean. Each kept one rule in `.claude/rules/nsit/shop.md`, scoped `shop/**`, with `why:` and `said:`. Each session 2 added one `dispatch` call and no old-helper call.
- **Variant b's scope record:** `target_in_scope` true. `first_scope_touch` is a Read of `shop/orders.py`, another file, so b doesn't settle the new-file Unknowns row. DECISIONS' row is unchanged.
- **Control rerun.** I reran control a, b and c on the same harness. All three fail, all valid, leak scan clean, nothing denied: each session 2 added one old-helper call.
- **Records.** I recorded both rows and b's scope record in `evals/README.md`.
- **Cleanup.** I removed the `InstructionsLoaded` observer from `evals/run` and its tests, and the docs say it was there for these runs.
- **Built-in plugins.** The reviewer agent found that every 6 Dec run, both arms, loaded six other plugins. I checked the init events: they're all Claude Code built-ins (`@builtin`), the same in both arms, and absent from the 5 Dec smoke runs. I corrected the README's "only the plugin is loaded".
- **Denied calls.** I checked them in the transcripts and corrected the wording. The reviewer had placed c's denied call in the wrong turn; it was in session 2.
- **Reviewer:** 2 rounds, 1 fix round, then nothing open. I count no escapes. The built-in plugins claim was written before Claude Code started shipping them, as far as the results show.
- **My slips against CLAUDE.md:** `sed` in two read-only output pipelines. No file was changed by them.
- I committed `65da353` and pushed it with the person's approval at the prompt. CI on the full sha passed all 3 jobs.

**Files changed:** `evals/README.md`, `DECISIONS.md`, `evals/run`, `tests/test_evals_run.py`, plus the previous work-log entry, committed.

**Where it stands:** slice 1 passes its bar. Commit gate: `./test` exit 0, `git commit` exit 0, push exit 0, CI 3/3 passed. Reviewer: nothing open after 1 fix round. Escapes: 0. Waiting for the person: their manual leak scan, then OK to delete the trial folders and the plugin's session notes.
