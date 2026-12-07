**Their words:**

> not another path patch. a tag is never a lesson when my prompt in that turn names both commands. then one fix check, commit and push.

**What I did:**

- I built the person's rule where Stop decides a tag is a lesson. When the turn's prompt names both the failed and the working command, the pair is dropped and the rule is kept as the person's, and the log says so.
- To make that check possible, the prompt note now keeps the turn's prompt, scrubbed, in the plugin's data folder.
- A command counts as named in the person's words as it does in rule text, in any case, and a one-word command also counts as a whole word.
- I added three tests: the reviewer's scenario, prompts that name only one command, and the note holding no secret. I recorded the call in DECISIONS §12 as call 12.
- I ran the pinned formatter on the two changed files. `./test` passed (exit 0).
- I started one fix-check reviewer on this fix and the earlier `tasks.md` retire fix. It is still running; I have no result yet.

**Files changed:** `solution/hooks/nsit/main.py`, `solution/hooks/nsit/lessons.py`, `tests/test_plugin_lessons.py`, `DECISIONS.md`

**Where it stands:** job 4 is waiting for the fix check, then the commit and push. Then the word-list unit, then the job 3 runs.
