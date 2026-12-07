**Their words:**

(none since the last entry)

**What I did:**

- The reviewer on "keep less" reported two bugs, both found by reading. In each, the new check missed a command the old text check caught, so the person's own rule could be learned as a lesson with a guard against their command:
  - a command of five or more words written out without backticks;
  - a command named after the first 1,000 words of a long prompt.
- It also left three notes: the note's size, digests of short words can be guessed, and the word edges are now looser.
- I fixed both:
  - marks now cover runs of up to eight words, and a longer command counts by its first eight;
  - a prompt over 1,000 words is marked on its first and last 500;
  - backticked spans are capped at 200 to bound the size.
- I added regression tests and updated call 13 in DECISIONS §12. `./test` passed (exit 0).
- I started one fix-check reviewer on these fixes. It is still running; I have no result yet.

**Files changed:** `solution/hooks/nsit/lessons.py`, `tests/test_plugin_lessons.py`, `DECISIONS.md`

**Where it stands:** waiting for the fix check. Then I'll commit "keep less" and push. Job 2's patch still waits on the person's "yes land job 2".
