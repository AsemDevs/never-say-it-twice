**Their words:** none since the last entry (the stop hook asked again for `./test` or a reason; I said why it isn't run in this checkout).

**What I did:** the fix check on my "Whenever the plugin quotes a rule …" wording found 1 bug, which I introduced: the end-check ask at session start scrubs the rule's text again (`expiry._flat`), so "whenever … no second scrub" was false. I narrowed the bullet to "Some of the places the plugin quotes a rule to Claude, such as …" with only the two verified cases, started one more fix check, and reran the clone's `./test`. This is the second fix round on this bullet: if it fails again, I stop and report it.

**Files changed:** in the scratch clone: `README.md`. In this checkout: this entry.

**Where it stands:** not finished: waiting on the fix check and `./test`.
