**Their words:**

yes fix round 2. yes reword d. commit the drafts-copied entry as it is, /Users/Shared names nobody. the session "finishing: scrubber hardening" is building the scrubber hardening as a patch, so skip that unit and apply its patch when it's ready.

**What I did:**
- Fix round 2 in `notes/spec.md`:
  - extension 2 now also counts stop-moment rules in the Stop hook and start-moment rules at session start;
  - the overrides list gained a §12 bullet naming the two deliberate exceptions to "rules without a guard are never counted or blocked".
- I reworded job 3 d's session 2 export prompt to "dumps the cohort table to a spreadsheet file", as they approved.
- I marked the scrubber hardening unit as built by the other session as a patch, for me to apply when it's ready. My estimate is now about 26 h, with about 19 h of slack.
- `./test` passed. I started a fresh reviewer on these changes only. It is still running, and I haven't seen its result.
- Their call: the other session's drafts-copied work-log entry goes into the commit as it is.

**Files changed:** notes/spec.md

**Where it stands:** not finished: waiting for the fix check, then the commit, then a push on their approval.
