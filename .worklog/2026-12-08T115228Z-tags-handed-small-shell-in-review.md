**Their words:**

yes small shell block, and yes reviewer line shell. bars for the small one: nothing main denies today may pass. a block with no fixed folder like **/migrations/** or *.lock must not stop git checkout main or rm notes.txt. the migration file write from my prisma case is blocked. reads and npx prisma migrate dev pass. one build and one review. if the landing review finds any step back from main, fall back to the plain cat fix for the plugin's own files. order: tag hand over, small shell block, guard unit, then the plain line

**What I did:**

- **Tag unit:** the fix-check stand-in found nothing open, with 3 notes, which I recorded as known limits in DECISIONS.
  - Proof on a fresh clone of main `bb4a9c4`: `./test` passed all 7 checks, and `./check` had no FAIL.
  - Patch and README are in the shared trials folder under unseen-tags, sha256 `8ea3e273…`.
  - I handed it to slice 3. Slice 3 confirmed the checksum, dropped no-add-tag.patch and queued unseen-tags.
- **Reviewer line:** I merged one clause into reviewer.md's "bypassed or misfire" sentence, in its own clone; `./test` passes there. Patch and README are in the trials folder under reviewer-line-shell, sha256 `bbacf401…`. Slice 3 is asking the person to confirm it in its own session.
- **Shell block:** slice 3 said its person dropped the big patch and wants the smaller one on main. I told it the person's bars.
- **Small shell block,** in a fresh clone of main `bb4a9c4`, tests first. The new tests failed; main's own-files denials all held in the baseline test.
  - **The rule in `guards.py`:** a Bash call breaks a path guard when it names the guarded files and holds a write sign. It names them by the fixed folder as a whole path, also from the payload's `cwd`. A glob with no fixed folder is named only by a word it matches.
  - **`main.py`:** `_plain_look` lets looks be joined by pipes and lists, with output thrown away. Main's deny is otherwise unchanged. `on_pretool` passes `cwd`.
  - All 766 tests pass, and `./test` passes all 7 checks after one formatting fix.
  - I updated DECISIONS (with the known cost and gaps) and the README.
- I started the one review in the background. It starts from slice 3's five findings and the person's bars. It has not reported yet.
- The person's plain-line request is next after the guard unit.

**Files changed:** this entry only, in this checkout. In the shared trials folder: unseen-tags and reviewer-line-shell, each with its patch and README. In scratch clones: the tag unit's `DECISIONS.md`; the reviewer line's `.claude/agents/reviewer.md`; the small shell block's `solution/hooks/nsit/guards.py`, `solution/hooks/nsit/main.py`, `tests/test_plugin_shell_writes.py`, `tests/test_plugin_guards.py`, `DECISIONS.md` and `README.md`.

**Where it stands:** the tag unit and the reviewer line are handed over. The small shell block is waiting for its review.
