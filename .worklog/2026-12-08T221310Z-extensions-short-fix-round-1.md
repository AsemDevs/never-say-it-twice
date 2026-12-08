**Their words:** none since the last entry.

**What I did:** the reviewer on the shortened Extensions section found 1 bug and 2 notes. The bug: the failing-command row left out that the failure and the working command must be in the same turn; across turns no lesson guard is kept, so "then blocked" would be false. Note 1: "ends once that code is gone" can read as "at once", when it ends at the next session start. Note 2: nothing in slice 3's staged batch makes a row false. I added "in the same turn" and "at the next session start", and started a fresh fix check. The clone's `./test` began before these edits, so I'll run it again on the final tree.

**Files changed:** in the scratch clone: `README.md`. In this checkout: this entry.

**Where it stands:** not finished: waiting on the fix check and a fresh `./test`, then the patch goes to slice 3.
