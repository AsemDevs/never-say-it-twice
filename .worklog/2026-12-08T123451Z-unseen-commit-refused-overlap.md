**Their words:**

(none since the last entry)

**What I did:**

- The unseen-tags round 1 recheck (a real reviewer here) found nothing open. Its note: an explanation that ends on a line like `<nsit task="…"> works too: … | why: …` still lets the example tag above it plant a rule. That was the same risk before the patch.
- `git commit` exited 1: the commit hook refused, because another review's mark existed while the recheck ran, so the verdict wasn't recorded. Nothing was committed; the push that followed sent nothing new (HEAD is still `38f96bb`).
- The foreign mark (agent id a3f4e2331bcce7838, written 12:27 UTC, on my staged tree) is in this checkout's git folder. None of my reviewers has that id, so another session's reviewer ran with this checkout as its working folder.
- I left the mark, since it may belong to a live review. I asked the three sessions whose it is. Once it's gone, I'll run the recheck again on its own.

**Files changed:** none committed. Uncommitted: unseen-tags round 1.

**Where it stands:** blocked until that foreign review ends or its mark is cleared; then a fresh recheck and the commit.
