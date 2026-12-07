**Their words:**

removed. committed. the scrubber hardening patch is ready in the trials folder under scrubber-hardening. its readme says how to apply it and how to resolve the one conflict in decisions. land it right after basics as its own unit.

**What I did:**
- I confirmed their work-log commit (`9cf685d`) and the six deny lines they removed from `.claude/settings.json`.
- I started a fresh reviewer as the fix check on Basics' round 1: the three bug fixes, the blocker and the MIT licence. It is still running, and I haven't seen its result.
- I listed the patch folder: a README, `scrubber-hardening.patch` and an eval run folder. Reading its README hit the read fence again, like the README drafts earlier. I didn't get round it with Bash.

**Files changed:** none

**Where it stands:** waiting for the Basics fix check. The scrubber hardening unit, next after Basics, needs the patch folder to be readable.
