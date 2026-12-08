**Their words:** none since the last entry.

**What I did:**
- The reviewer of the combined patch found 1 bug and 3 notes. The bug: the scrubber bullet said your words "aren't kept" for any secret said in plain words. They're left unquoted only when they mention a password, token, key, secret or credentials, and DECISIONS lists plain-word secrets that are still quoted. I narrowed the sentence to that condition.
- I took note 2: "Claude told so" in the Haiku follow-up reverted to "Claude was told so".
- I left note 1: four bullets have three sentences if the bold lead counts as one; I counted the lead as the item's name.
- I left note 3: a duplicate of an already guarded rule in a flagged turn is told nothing. That was already missing before this change.
- A fresh fix check is running. The clone's `./test` started before these edits, so I'll run it again on the final tree.

**Files changed:** in the combined scratch clone: `README.md`. In this checkout: this entry.

**Where it stands:** not finished: waiting on the fix check and a fresh `./test`.
