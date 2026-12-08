# Folder change: round 1 fixed, fix check running

**Their words:** none since the last entry. The review agent reported.

**What I did:**
- The review agent (a general-purpose agent with the reviewer rules, in my clone) found 2 bugs and 1 note. It confirmed there was no guard bypass, no leak and no block loop, and that stdout stays main's.
  - bug 1: after a replace back to the one file, a later re-tag was widened again and blocked as a duplicate;
  - bug 2: the end ask and the told line went out together, and the end ask's replace narrowed the rule back;
  - note: a widened rule could also get the wide-scope ask.
- My fixes:
  - a file a live rule is already kept for alone is never widened;
  - with the end ask, the told line goes inside that ask, which names `scope="folder/**"`; the end ask's text is unchanged otherwise;
  - no wide-scope ask for a widened rule.
- One regression test per finding. All three fail on the pre-fix code and pass now. `./test`: everything passes except the clone's git-hooks check.
- I added fix round 1 to the DECISIONS entry and started a fresh agent to check only the fixes.

**Files changed:** this entry. Outside the repo: the folder clone.

**Where it stands:** waiting for the fix check. Then the 24 Sonnet runs, then the patch to slice 3. Fix rounds so far: 1.
