**Their words:**

new unit in your own clone of main, patch to slice 3. two skills in solution/skills, typed by the person only. rules: a table of every kept rule, why, who, when, where, its end, its block. remember: keeps the rule i state through the same tag. use plugin-dev's skill guide and reviewer. bar: a session that never types them behaves as before. scenario first

**What I did:**

- Read the handoff, the build slices in DECISIONS.md, and the Stop hook's tag path in the plugin's entry point. Tags are kept in any turn whose prompt note matches, nominated or not, so "remember" can go through the same tag with no hook change.
- Started the `researcher` agent on the doc facts the scenario depends on: how a plugin skill is typed, what `disable-model-invocation` keeps out of context, what UserPromptSubmit sees for a typed skill, whether `` !`command` `` injection and `allowed-tools` work in the strictest mode, and whether `claude -p` can invoke a user-only skill. It is still running.
- No clone, no code and no scenario yet: the scenario waits on those answers.

**Files changed:** none (this entry only).

**Where it stands:** not finished. Waiting on the researcher's answers, then I show the scenario before building.
