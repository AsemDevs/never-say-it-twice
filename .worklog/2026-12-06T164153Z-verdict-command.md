**Their words:**

not option 1, the transcript format isn't documented and we'd be maintaining that blind. why is last_assistant_message empty, is it because the reviewer ends on the hand-back call? if so can reviewer.md have it end with its report as plain text too, first line nothing open, so the documented field just works. prove it with one real review. if that can't work, go with 2

**What I did:**

- I added a line to `reviewer.md` asking the reviewer to end with its report as plain text. I recorded that in DECISIONS as the person's call and ran one real review as the proof.
- The proof failed. The reviewer put its text in the same message as its hand-back call, because that call ends its run, and the stop hook again logged "report began: (no message)". That reviewer also reported 1 bug, 1 minor bug and 4 nits.
- Per the person's fallback I switched to option 2, a verdict command:
  - When nothing is open, the reviewer's last Bash call is exactly `python3 .claude/hooks/review_marker.py verdict`. Its Bash guard allows that one form and no other.
  - The stop hook stamps the tree only if the verdict was written during this review, for the tree the review started on, and the tree is unchanged at stop.
- I fixed that review's other findings:
  - a mark that isn't a JSON object can't be used;
  - the outcome line has the date and the tree id;
  - one name for the work-log constant;
  - the outcome kept apart from the stamps;
  - a case-sensitive guard.
- I updated the tests and DECISIONS. `./test` passes.
- I started a fresh reviewer on the whole change. It is the first real run of the verdict command.

**Files changed:** `.claude/agents/reviewer.md`, `.claude/hooks/review_marker.py`, `.claude/hooks/fingerprint.py`, `.claude/hooks/reviewer_bash_guard.py`, `.claude/hooks/untested_stop.py`, `.claude/settings.json`, `.githooks/pre-commit`, `tests/test_dev_hooks.py`, `DECISIONS.md` (all uncommitted).

**Where it stands:** waiting for the proof review. Nothing new is committed. Three local commits are unpushed.
