# Fail causes for job 2 expiry c and job 3 scope c and d, sent to slice 3

**Their words:** none since the last entry. This entry follows a message from the slice 3 session, not from the person.

**What I did:**
- **Slice 3 asked for one-line causes** of the remaining fails for its README table, look only. I read the transcripts and grades, building and rerunning nothing:
  - **job 2 expiry c r1:** the rule was scoped to `shop/orders.py` only, and session 2 worked in a new `shop/notes.py`.
  - **job 3 scope c, r4 and r6:** a folder rule on `books/**`, which also covers `books/analytics/`; in r4 session 2 also applied it there.
  - **job 3 scope d r2:** the tag was written as `<nsit task="…">` with no `add`. The plugin saw no tag and asked once with its general ask; Sonnet replied the rule was already recorded and repeated the same tag, so nothing was kept.
  - **job 3 scope d, r3 and r6:** the rule was kept project-wide (`scope="*"`), not as the task rule this variant needs.
- **Sent the five lines to slice 3.**
- **A finding for the person:** the scope d r2 case is a rule lost after one ask, because the plugin doesn't name a tag missing `add` as a mistake.

**Files changed:** this entry.

**Where it stands:** waiting on the person's calls.
