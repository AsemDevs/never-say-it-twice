# The wide-scope ask: built in a clone, its wording shown, job 3 scope a to d run three times each

**Their words:** "yes wide scope ask. build it in your clone, tests first, show me the wording before it goes anywhere, then run job 3 scope a to d three times each from your clone. the missing add tag is already with the finishing session"

**What I did:**
- **Built the ask in a fresh scratch clone of main, tests first.** The 14 new tests failed first, then `./test` passed.
  - PreToolUse now notes, for each session, the project files its file tool calls went ahead on, outside `.claude/`.
  - The Stop hook asks once when it keeps a folder rule whose scope is wider than that work: the scope's fixed folder holds every changed file only inside its subfolders, and has other subfolders the session didn't touch.
  - The ask is quiet for rules that apply everywhere, a scope naming one path, after a block, and any folder name the scrubber would change.
- **Showed the person the ask's wording** before the runs.
- **Ran job 3's scope scenario, variants a to d, three times each on Sonnet from the clone.** a 3 of 3, b 2 of 3, c 3 of 3, d 1 of 3.
  - **Where the ask fired:** it fired twice.
    - c r3: Claude narrowed the rule to the billing folder and passed.
    - b r3: Claude answered that the rule is about a kind of work anywhere in the books folder, so it kept the scope; the run failed the kept check, while its behaviour passed.
  - **d's two fails:** both are rules kept for every file, which this ask doesn't cover.
- **Did not hand the patch over yet.** The person's words didn't say to.

**Files changed:** this entry. Outside the repo: the patch and run outputs in the shared trials folder.

**Where it stands:** waiting on the person: hand it to slice 3 to review and hold, or drop it.
