## Their words

keep the folder. when a cd is skipped, the lesson says which folder the command ran in. failing test first, then straight to audit and slice 3, cleanup reruns job 4 failure a and b on it. if it's not on main by the time the rest has landed, we ship without it and add it to known limits

add to your folder patch: under a pipe to tail, these failures aren't seen, so nothing is learned: make's No rule to make target, No module named pytest, and zsh's command not found: python. add them to the failed output patterns, failing test from each first. also check cd svc && make test is read once your folder fix is in

## What I did

- Slice 3 told me:
  - the env prefix fix landed in 5c4d92b and the failure-a fix in 583929e, each with both CI checks green (I checked 5c4d92b's runs myself);
  - the person dropped the README shop line;
  - the last batch is my folder fix plus cleanup's results.
- Audit reviewed the failure-a fix and found no blocker.
- Folder: I wrote `tests/test_plugin_lesson_folder.py` first and saw it fail. Then:
  - `lessons.folder` reads the folder from the skipped `cd` parts;
  - the turn's record keeps it per command, and it goes into the next turn;
  - the rule's lesson gets optional `failed_in`/`worked_in`;
  - the source line and the next session's block name it;
  - the guard stays the bare command.
- Three failure lines: I wrote `tests/test_plugin_tail_failures.py` with a case for each and saw them fail. Then I added make's "No rule to make target", python's "No module named", and zsh's "command not found: x" to the failure patterns.
- `cd svc && make test`: the tail form and a plain call that worked were read with folder `svc`, but a plain failing call wasn't. The env prefix rule had assumed the failure hook carries no output, which is wrong: its error text holds the output. With a failing test first, I made the failure hook pass that text for calls that start with `cd`/`export`, counted only with a failure line and no cd error. I corrected the DECISIONS bullet that said otherwise.
- I wrote the patch to the shared trials folder (`envload/lesson-folder-on-583929e.diff`, sha256 b85e42c6…4150), on 583929e. In a fresh clone there, `./test` passes except "git hooks are on", since that clone was never set up. ruff format needed one fix, which I made with the pinned ruff.
- I ran no reviewer of my own, since the person sent it straight to audit.
- I sent it to audit, slice 3 and cleanup, which will run the job 4 failure a and b reruns.

## Files changed

The patch file in the shared trials folder, and this entry. Nothing else changed in the repo.

## Where it stands

Sent. Waiting for audit's review, cleanup's reruns and slice 3's landing. If it isn't on main when the rest has landed, we ship without it and add it to known limits.
