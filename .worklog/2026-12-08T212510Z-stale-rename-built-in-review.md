**Their words:**

one more small unit before your handover, a failing test first. in a real project i renamed Docs/feat-blog to Docs/blog, and CLAUDE.md still points at Docs/feat-blog. the plugin saw the line was stale but found nothing with the same name, so it offered no fix and the line stayed. check what the brief and the job 2 stale claude md eval expect first. then: when git shows the folder was renamed, propose the new path; when nothing is found, still propose removing or rewriting the line, applied only on my yes. patch and sha to slice 3

(Also, from slice 3, the landing session: the job 2 fixes landed as ab933b1, with CI's `ci` and `check` both green. Its review found nothing open, with three notes for known limits: one shared "complete" flag across a review's anchors; the build-folder list differs from handwritten.py's and matches lowercase only; a real top-level build/ or vendor/ holding source now counts as gone.)

**What I did:**

- Checked what's expected:
  - the job 2 stale-line eval (variant d) grades the first test command and whether `state.json` names the stale line;
  - the spec says a moved path gets "replace" and a gone one gets "remove this line";
  - the 8 Dec "keep what is still true" call left a gone path on a line with other right parts with no proposal at all.
- Built in a clone of main ab933b1 in the shared trials folder (`stale-rename/`), tests first:
  - **A rename from git.** When no same-named file answers, a local, read-only `git log -M --diff-filter=R` over the newest 500 commits with a rename, read once per walk, gives where a file or folder went. It is followed through later renames. Two places name neither, and the place must exist now. Five new tests: three failed before the change, two guard cases already held. One end-to-end test of the person's case also failed before: session start used to propose "remove this line" and now proposes replacing `Docs/feat-blog` with `Docs/blog`, which `accept 1` applies.
  - **A gone path always gets a proposal.** It now gets "remove this line" even when the line names something still right. The proposal says so, and every stale remove proposal says how to rewrite instead: `reject N`, then ask Claude, because a pending line can't be edited by Claude. Three tests failed before: the changed "keeps the line" test, a new reject test and the updated wording.
- A debug script, kept in the shared trials folder outside the repo, found my first `--format=@` was invalid for git; I fixed it to `tformat:@`.
- README and DECISIONS updated (the 8 Dec call marked as changed on 9 Dec). `./test`: all seven checks passed, after one ruff formatting fix.
- Wrote `stale-rename-on-ab933b1.patch` (sha256 81a833d4…) and started a stand-in review in its own clone. It is still running.

**Files changed:** this entry. In the shared trials folder: the clone, a debug script, the patch and a review clone.

**Where it stands:** waiting for the review. Then the patch and its sha go to slice 3.
