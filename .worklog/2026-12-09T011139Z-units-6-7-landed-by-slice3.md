**Their words:** (none since the last entry; a message came from the slice 3 session)

**What I did:** Slice 3 told me units 6 (pipe failure) and 7 (unpaired ask) landed in its batch 7, f404642, with CI running. It applied them without their README part and moved their two README sentences into the how-it-works page. Its review found one bug, the README line on when a reply with no tag gets a second ask, which the person fixed in their own words. Its review left two notes, neither blocking:
- whether a command didn't run is judged on the whole call's output, so in a `;` chain every npm command is marked as not run when only one is missing;
- in a turn with `nsit allow rN`, the ask can ask for a lesson that already exists.

I checked that f404642 is in this checkout. I changed nothing and replied to no one.

**Files changed:** none.

**Where it stands:** units 6 and 7 are landed by slice 3; their CI result is slice 3's to report. The two notes are open, and acting on them is the person's call. The spike's folders still wait for "clear spike".
