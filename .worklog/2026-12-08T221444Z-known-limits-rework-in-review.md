**Their words:** rework the readme known limits too, same patch as the extensions trim. move the tag item to how it works: it is the design, not a limit. keep only limits a normal user can meet, two sentences each at most: claude decides what to keep, guards catch slips not intent, the scrubber can miss or cut, duplicates are read by words, smaller models scope rules too narrow or wide, squash merges. move the haiku numbers to how it was tested. the crafted input edge cases from your limits patch go to decisions under known limits kept here, not in the readme. keep every claim true to the code. patch and sha to slice 3

**What I did:**
- The fix check on the shortened Extensions rows found nothing open.
- My README limits patch is staged in slice 3's batch 2, not committed yet. So I built a combined clone: main `1a92846` plus slice 3's staged README, DECISIONS and LICENSE as its base, and the extensions trim on top.
- In that clone I reworked Known limits to six bullets of at most two sentences each, the ones the person named. I moved the tag item into "How it works" (job 1, step 2). I narrowed its old claim "a tag quoted from a file can't plant a rule", which DECISIONS' record that a tag Claude is led to write is kept makes too strong. I moved the Haiku numbers to "How it was tested", and moved my two crafted-input bullets to DECISIONS' "Known limits kept here, not in the README".
- The clone's `./test` and a fresh reviewer are running.

**Files changed:** in the combined scratch clone: `README.md`, `DECISIONS.md`. In this checkout: this entry.

**Where it stands:** not finished: waiting on the review and `./test`. The patch will be built against slice 3's staged batch 2, so it applies after that lands.
