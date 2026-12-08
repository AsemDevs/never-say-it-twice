**Their words:**

while you wait, one docs patch in your own clone for slice 3 to land, no code changes. DECISIONS line 3 still says nothing in solution is built. fix that status line and every planned or not built yet line the code has passed, read the code before changing each. add one line at the top of notes/spec.md saying it is the build plan and what is still open

**What I did:**

- **The base:** a fresh scratch clone of main at dbf8c7e.
- **Finding the lines:** I searched DECISIONS for planned and not-built wording, and read each passage and the matching code.
  - Built: job 3's task and moment rules (task cues as context, the moment deny and stop block), and the .env values.
  - Not built: extensions 2 and 3, the replay, the "kept: …" receipt, and job 1's variant d.
- **DECISIONS:**
  - Line 3 now says the six jobs are built, and that the extensions and the receipt aren't yet.
  - Job 3's lines are marked built: §1's table cell, the task/moment bullet, the guard-exceptions list, the Cost line and §18.
  - Extensions 2 and 3 are marked not built yet in the exceptions list.
  - The .env "not built yet" bullet now says it was built later.
  - Variant d and the receipt are left as they are, since they still aren't built.
- **notes/spec.md:** a new top line says it is the build plan and lists what is still open.
- **Checks:** ./test in the clone passes except the hooks-path check.
- **The hand-over:** I wrote docs-status.patch (sha256 b880eae8…) to the trials folder's reminder-fix folder and sent it to slice 3 to land.

**Files changed:** none in this checkout except this entry. The patch is in the trials folder.

**Where it stands:** handed to slice 3, which lands it. The anchor ask is still in slice 3's review.
