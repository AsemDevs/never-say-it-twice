**Their words:**

(none since the last entry)

**What I did:**

- The job 5 session handed over the code half of the reminder fix (sha 4d24e40b…, on `6fbf78c`). It does two things:
  - a tag not at the end of the reply, or in an earlier message of the turn, gets one ask;
  - every `store.add` refusal but three is told back once.
- The reminder wording is unchanged. That session says this was its person's call (8 Dec), which isn't confirmed by my person yet.
- That session's evals on the patched tree (Sonnet, plugin arm):
  - expiry b 3/3;
  - job 1 a to c 3/3 each;
  - scope a 3/3, b 2/3, c 3/6 over two sets, d 1/3.
  - Main without the patch also got d 1/3.
- The after-block case is listed there as a known limit, for the person to decide.
- I checked the hash and applied it (clean). `./test` passed and `./check` has no FAIL. I started a reviewer on the transcript reading and the stop logic; it is still running.

**Files changed:** uncommitted: `solution/hooks/nsit/main.py`, `nominate.py`, `tags.py`, new `tests/test_plugin_tag_place.py`.

**Where it stands:** waiting for the reviewer, and for the person on the after-block case and on recording the "code half only" call.
