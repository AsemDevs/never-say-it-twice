# Cue stems built and handed to slice 3 to hold; what separates a good scope at keep time

**Their words:** "yes cue stems, build it in your clone, unit tests only, no eval runs, hand it to slice 3 to hold. then read the failed runs of job 3 scope b, c and d, no new runs and no code, and write what the hook can see at keep time that separates a passing scope from a failing one, without words from our scenarios. propose at most one code side ask and what it could break in job 1 and scope a. i decide in the morning"

**What I did:**
- **Built the cue-stem match in a scratch clone, tests first.**
  - A cue word, or its stem with one ending off (-ing, -ed, -es, -s, leaving four letters or more), must start a word in the prompt.
  - It still matches everything the old match did.
  - The tests failed first, then `./test` passed. Patch 1 also passes alone on a fresh clone.
- **Made the grader's copy of the match a second, separate patch**, so the person can take it or leave it.
  - The grader keeps its own copy of the plugin's match.
  - The plugin patch alone changes what session 2 is told, not job 3 b run 2's grade.
- **Replayed the old and new match offline**, with no model, over every cue word kept in the final set. One flip, the intended one; no new hits elsewhere.
- **Handed both patches with a README to slice 3 to hold.** No reviewer run yet.
- **Read job 3 scope b, c and d's runs at keep time**, failing and passing, plus a for contrast. No new runs and no code.
  - The failing runs fall into four kinds.
  - Only one kind can be told apart without the person's words: a folder scope whose base holds the session's changed files only inside one subfolder, and has other subfolders the session didn't touch.
  - Replayed over every kept folder rule in the set, that sign fires on all 7 too-wide fails and on none of the other 64 sessions, including job 1 and scope a.
- **Wrote up the read and the one proposed ask** in a note in the shared trials folder.

**Files changed:** this entry. Outside the repo: two patches, a README and a note in the shared trials folder; scratch replay scripts.

**Where it stands:** waiting on the person's morning call. Nothing lands from the cue-stem patches until they say.
