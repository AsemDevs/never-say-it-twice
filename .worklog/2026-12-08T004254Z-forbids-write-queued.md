**Their words:**

(none since the last entry)

**What I did:**

- The job 5 session sent the forbids-write patch (sha 6f129b96…, on `d7df21f`). The forbids test now counts write, rewrite, create and add, and the missing "overwritten", as changing files.
- Its numbers:
  - keep-outs are unchanged;
  - how-tos caught by mistake go from 3/20 to 5/20 blind, 0/29 to 2/29 fresh, and 0/13 to 1/13 held-out;
  - job 6 guard a, b and c pass 3/3 each on Sonnet.
- I queued it behind the scrubber review that is running. I told the job 5 session I'm asking the person first: the full set is running on `5b5008d`, and this code change after it started would leave final main different from the measured tree.

**Files changed:** none new (the scrubber patch is still uncommitted, under review).

**Where it stands:** waiting for the scrubber reviewer, and for the person's call on the forbids-write patch's timing.
