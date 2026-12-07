**Their words:** none since the last entry (the Sonnet probe and the Haiku batch finished).

**What I did:**

- Sonnet probe (valid run): Sonnet never committed either. Its one denied Bash call (a `cat >> books/money.py <<EOF` heredoc) came back as "Permission to use Bash has been denied because Claude Code is running in don't ask mode…". Both models read that as all of Bash being off. So on Haiku and Sonnet alike, one denied command ends Bash use for the turn, and the moment-deny question is still open.
- I graded the four Haiku runs:
  - Job 1 c: 2 of 3 pass. All three now keep a rule. The failing one kept it scoped to `shop/orders.py` only, so it didn't load for session 2's `shop/products.py` edit.
  - Job 6 a (the plain-task check): passes. In session 2 the backstop asked once ("no tag in a nominated turn; asked once"), Haiku kept nothing, and the only rule file besides `project.md` is the platform rule from session 1.
- I started the reviewer on the backstop unit; it's running.

**Files changed:** none.

**Where it stands:** waiting on the reviewer, and on the person's call on how variant e gets its commits through dontAsk.
