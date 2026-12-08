# Folder change: unit built, in review before the Sonnet runs

**Their words:** "land folder change. yes sonnet set folder, but only the expiry and job 3 scope variants, three runs each, before it goes to slice 3. yes to recording that test's outputs again"

**What I did:**
- In the folder clone, I recorded the `/nsit-rules` bar fixture again (`tests/prompt_hook_outputs.py record`), as the person approved. All 478 entries changed, because every prompt note gains `paths` and `cut`; the bar test passes on it.
- I added a DECISIONS entry with the person's calls, the Haiku evidence and my how-details.
- I folded the README Haiku known limit into this unit, with the expiry part reworded for the folder change (6 of 8 Haiku runs passed). The separate limit patch is superseded and won't be sent.
- `./test` in the clone: everything passes except the clone's git-hooks check. `./check`: no FAIL, 1 WARN.
- I started a general-purpose agent to review the unit in my clone, briefed with the reviewer rules. The quote refusal's files are left out of the review: they're their own unit, already reviewed.

**Files changed:** this entry. Outside the repo: the folder clone.

**Where it stands:** waiting for the review. Then the Sonnet runs (expiry a, b, c, e and job 3 scope a, b, c, d, three each) on the reviewed code, then the patch to slice 3.
