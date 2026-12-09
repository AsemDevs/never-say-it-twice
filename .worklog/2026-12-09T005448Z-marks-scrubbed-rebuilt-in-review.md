**Their words:** none since the last entry. Slice 3's session relayed the person's call on marks scrubbed: "marks scrubbed only when the scrubber changes the prompt, the same rule as the sentence digests in lasts about rule". It asked me to rebuild patch 3 that way on batch 7's sha, with a test for the redis-URL case, one showing an unchanged prompt's marks are as before, and the person's words in DECISIONS §15. It's approved in that form for batch 8.

**What I did:**
- Batch 7 isn't pushed yet (origin is still 0d4d958). I rebuilt patch 3 on my clone of 0d4d958, on top of patches 1 and 2.
- The marks now come from the scrubbed prompt when it mentions a secret or the scrubber changes it, otherwise from the raw prompt. This gives the same digests as the first build, since a prompt the scrubber leaves alone is its own scrubbed text. I wrote it in the person's form so the rule reads in the code. The lasts condition reuses the one scrub.
- I added a test that an unchanged prompt's marks equal `prompt_marks` of the raw prompt. The redis-URL test was already there.
- I updated DECISIONS §15 with the person's words.
- `./test` in the clone: everything passed but the git-hooks line (fresh clone).
- A general-purpose stand-in is reviewing the patch.

**Files changed:** in the clone only: DECISIONS.md, solution/hooks/nsit/main.py, tests/test_plugin_end_ask.py. This entry.

**Where it stands:** not finished: waiting for the review, then batch 7's sha to move all three patches onto.
