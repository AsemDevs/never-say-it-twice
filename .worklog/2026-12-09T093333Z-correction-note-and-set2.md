**Their words:**
yes correction reminder line. build it in a clone, failing test first. then run scope c 6 times and every other variant once, 4 at a time. land only if scope c passes 2 of its first 3 and nothing else fails, through audit and slice 3. if it can't be green on main well before the deadline, stop and we keep 22 of 23

start the runs as soon as the suite passes, docs can follow. one set, 4 at a time: scope c 6 times on your fix, every other variant once, and job 4 failure a and b 3 times each on the folder patch. scope c first

**What I did:**
- Built the correction note in a clone of main.
  - Wrote a failing test first in test_plugin_nominate.py and saw it fail.
  - Then added `nominate.CORRECTION_NOTE`: on a message the word list flags, the reminder opens with "this message reads like a correction or a lasting preference, so before you finish, decide whether it needs the tag below". Every other message's reminder is unchanged.
- Updated the tests that pinned the exact reminder text for a flagged prompt (hooks, nominate, ending).
- Re-recorded the prompt-hook fixture, after checking it recorded unchanged on main's code first.
- Added a DECISIONS sub-bullet "The correction note" and one clause in docs/how-it-works.md.
- Moved the clone onto main at 6ec3fab, where slice 3 had landed my results r3 with green CI. ./test passed except the fresh-clone git hooks check, after ruff format reflowed one test line.
- The job 4 session sent its lesson-folder patch (on 583929e) for reruns of failure a and b, the person's ask. I applied it to a clone of 583929e, the hash matched, and ./test passed the same way.
- Started one set, 4 at a time, with scope c first: scope c 6 times and every other scored variant once on the correction note, and job 4 failure a and b 3 times each on the lesson-folder patch. That is 34 Sonnet runs.
- Started a stand-in reviewer on the correction note unit; its result isn't in yet.

**Files changed:** none here except this entry; code, tests and docs in scratchpad clones.

**Where it stands:** the set and the review are running. The correction note lands only if scope c passes 2 of its first 3, nothing else fails, and the review is clean.
