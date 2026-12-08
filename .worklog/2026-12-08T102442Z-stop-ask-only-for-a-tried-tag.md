# The no-tag Stop ask: only when a tag was tried and not kept

**Their words:**
- "leave the wording"
- "next unit: the stop text fires too much on a real project. three times in five prompts, on plain requests that had the words not, no and wrong in them, and once after the reply had already said nothing to keep. each time it prints the whole long instruction again. cut that down without losing real corrections. run the job 1 scenarios 3 times each to prove nothing dropped before it goes to slice 3"

**What I did:**
- **Left the wide-scope ask's wording as approved.**
- **Measured before building.**
  - Dropping no, not and wrong from the backstop would remove it from 16 of 82 labelled corrections, so I didn't build that.
  - Over every recorded run, the no-tag ask blocked 57 times:
    - after a reply with no tag in it at all, 31 blocks (23 Sonnet, 8 Haiku) kept no rule;
    - all 19 rules it saved came after a tag that was tried and broken or refused.
- **Built the change in a fresh scratch clone, tests first.**
  - The ask now goes out only when the reply tried a tag: a refused tag, a tag marker in the reply, or a tag earlier in the turn.
  - The ask's text is unchanged, so a broken tag still gets the full form. The reminder still goes out on every nominated prompt.
  - Two tests that pinned the old block on a reply with no tag now use a broken tag.
  - I added a DECISIONS line with the person's call and the numbers.
  - The new tests failed first, then `./test` passed.
- **Ran job 1's scenarios three times each on Sonnet from the clone.**
  - Correction a, b and c and recall e passed 3 of 3 each.
  - New-file f was invalid in all three for its usual harness reason. Its plain session 3 request, blocked in all three final-set runs, was not asked in any.
  - No ask fired in a to e: Sonnet kept the rule on the first try.
- **Handed the patch to slice 3** for review and landing.

**Files changed:** this entry. Outside the repo: the patch and run outputs in the shared trials folder; scratch scripts that count the backstop's blocks.

**Where it stands:** with slice 3 for review. Haiku, where the ask matters most, has not been run on it.
