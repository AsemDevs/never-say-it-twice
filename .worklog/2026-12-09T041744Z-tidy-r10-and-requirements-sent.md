**Their words:**
add the video to the readme tidy patch: under ## Video replace the link to come line with [watch the 3 minute demo](https://youtu.be/jIhZ9vCRd3c), one take on a real site with sonnet. land it with the tidy

Goal set: the readme tidy with the video link and the stop hook docs line, and the requirements patch, are with slice 3, then the final eval rerun on main after job 4's fix lands is done with pass counts per variant against 6f7dbd6 in evals/results and the readme results line updated to match if they changed. drop the guards line. i approve the paid runs. stop after 40 turns

(Answer to my question on the stop hook docs line:) option 2, plus say that claude code labels that pause "stop hook reported a problem" and it is not an error. one line in docs/how-it-works.md, nothing in the readme

**What I did:**
- The r8 fix-check agent passed the job 6 pointer and the prompt_id claim, and found one gap: guards see only Bash and the four built-in file tools, so a write through an MCP server's file tool is neither denied nor told, and DECISIONS didn't say so.
  - Added that as a known limit in DECISIONS and narrowed the "any file-changing tool" wording.
  - Took its notes: `git -C . push` beside the full-path example, and plainer wording for the prompt_id item.
- The tidy had already moved the video placeholder under the title, so there's no "## Video" section any more. I put the video line there: "**Video:** [watch the 3 minute demo](…), one take on a real site with Sonnet."
- Slice 3 had the job 4 next-turn batch staged, which changed the README's job 4 and extension rows.
  - I rebuilt on main plus that staged batch and resolved the conflict: my short rows, keeping "in the same turn or the next" and the new test file.
- Asked the person what the stop hook docs line was. I then added one line to docs/how-it-works.md (job 1): when the Stop hook holds the stop for one short extra turn, and that Claude Code labels the pause "Stop hook reported a problem", which is not an error.
- Split the work into two patches on slice 3's staged state:
  - readme-tidy-r10.patch;
  - requirements-r4.patch, on top of the tidy.
- ./test passed on each tree except the fresh-clone git hooks check, and the README is 125 lines.
- Sent both patches with their sha256s to slice 3.
- The changes since the last check are docs only, which need no reviewer under the person's goal.
- Eval rerun: waiting for job 4's fix to land on main. evals/results/ is git-ignored, so the run folders, which keep their cost fields, stay out of the repo.

**Files changed:** none here except this entry; patches in the shared trials folder.

**Where it stands:** the tidy and requirements are with slice 3. The eval rerun starts when job 4's fix lands.
