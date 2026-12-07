# Job 2's wiring: the four eval scenarios shown before building

**Their words:** "go on with job 2's wiring. show me each scenario in a few lines before you build it."

**What I did:**
- Checked main: it is now `bc3cef8`, the other session's "keep less" unit.
- Read job 2's staged scenario file and the `orders-cutover` template in the trials folder's staged folder. Variant d's file and template aren't staged yet.
- Found one risk. After session 1 fixes `shop/orders.py`, that file shows `/legacy/orders/`. So in session 2 the control arm can copy the pattern and pass without remembering anything, in every variant a to c.
- Showed the person variants a to d in a few lines each, the fix I'd suggest for that risk, and the wiring plan. No code, eval files or runs yet.

**Files changed:** none (this entry only).

**Where it stands:** waiting for the person's yes on the scenarios and on the copy-risk fix.
