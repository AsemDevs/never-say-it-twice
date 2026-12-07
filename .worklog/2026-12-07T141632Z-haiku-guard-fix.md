**Their words:**

> yes fix haiku first. look at job 1 b again: haiku's first tag had no guard. the plugin's own stop block then told it the rule names a path and has no guard, and haiku answered with Edit(shop/**). so the push for a guard is ours. it should only fire when my words forbid touching files or running a command, not whenever a rule names a path. when unsure, keep the rule with no guard. also give the real reason when a tag is malformed. rerun the six on haiku after.

**What I did:**

- I checked job 1 b's correction turn. As the person said, Haiku's first tag had no guard, the plugin's Stop block asked for one because the rule names a path, and Haiku answered `Edit(shop/**)`.
- I made the guard follow the person's words. UserPromptSubmit now saves in the prompt note whether the prompt forbids changing files or running a command (a small word list in the nominate module). The reminder's guard clause, the Stop backstop and `<nsit guard>` tags all apply only when it does. Otherwise a guard in an add tag is left off, the rule is still kept, and the log says so. The clause and the block now also say: a how-to rule gets no guard; when unsure, none.
- A malformed tag is now logged with what's wrong (for Haiku's job 1 a tag: no closing `</nsit>`) and the right form, instead of "not at the end of the reply".
- Tests: new ones for the word list (job 6's three corrections forbid; job 1's corrections don't), for the reminder with and without the guard clause, for job 1 b's case (no block, no guard, the next Write goes through), and for the malformed reasons. Two existing tests were updated to the new wording and the note requirement. `./test` passed.
- DECISIONS §5, §12 and the guard notes under Slice 2's build record the person's call and my details.
- I started the six Haiku reruns in the background, as the person asked.

**Files changed:** the plugin's main, nominate and tags modules; the plugin tests for guards, hooks and nominate; DECISIONS.md.

**Where it stands:** not finished: the reruns are going; then the reviewer, commit and push.
