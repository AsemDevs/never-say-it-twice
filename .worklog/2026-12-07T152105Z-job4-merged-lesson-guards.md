# Job 4 as a patch: merged onto the latest main, lessons build their own guard

**Their words:**

> yes lessons keep their guard, but the plugin builds it from the command it saw fail, never from the tag's own guard. yes rerun a and b after the merge.

**What I did:**
- Brought the scratch clone up to the latest main by stashing the patch, fast-forwarding and popping it back. Resolved the conflict in the plugin's main hook file:
  - main's "guard only when the words forbid" rule stays for every other rule;
  - a lesson's guard is now built from the command seen failing (`Bash(<failed> *)`), never taken from the tag;
  - I removed the old "guard would block the command that worked" branch, which can no longer happen.
- Wrote the tests first and saw them fail before the new function existed.
- Main's scenario-prompt test then failed: variant c's reworded prompt hits "make sure" in the correction-word list. I pinned it in that test's list, with a note.
- `./test` passed all seven checks. Saved the patch against the latest main.
- In passing I tried a `python3 -c` check. The repo's hook refused it, and I used grep instead.
- Started the a and b plugin reruns the person approved.
- Started a fresh stand-in reviewer, bugs and bypasses only, on the changes no reviewer had seen: the merge and the built guard, the grader's session-1 check, the scenario patterns and the template helper.
- Neither has reported yet.

**Files changed:** none in the repo (this entry only). In the scratch folder: the clone (main hook file, `lessons.py`, the lessons tests, the nominate scenario test; it now sits on the latest main), `job4-state.md` and a patch copy. In the trials folder: `job4-failures/job4-learn-from-failures.patch` and `job4-failures/job4-state.md`.

**Where it stands:** not finished. Waiting on the reviewer and the a and b reruns. Then the README update and the fresh-clone proof.
