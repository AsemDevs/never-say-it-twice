**Their words:**

none since the last entry (the researcher's report arrived).

**What I did:**

- The `researcher` agent reported from the docs. A plugin skill is typed as `/never-say-it-twice:<name>`. `disable-model-invocation: true` keeps its description out of context, but the docs contradict themselves on whether the name is still listed. UserPromptSubmit gets the typed line raw, slash command included. A skill's `` !`command` `` aborts unless a permission rule or `allowed-tools` allows it; `allowed-tools` in dontAsk is not documented. `claude -p` can start a typed skill; with `disable-model-invocation` that is not documented.
- I asked the advisor, which pointed out that the typed line itself holds `never` and `remember`, both on the nomination word list. This corrects my last entry: "remember" does need a small hook change, gated on the plugin's own `/never-say-it-twice:` prefix.
- I wrote up the scenario for both skills, two questions that are the person's calls, and the runs to approve. Nothing is built and no clone is made yet.

**Files changed:** none (this entry only).

**Where it stands:** waiting for the person: the scenario, the two calls and the probe.
