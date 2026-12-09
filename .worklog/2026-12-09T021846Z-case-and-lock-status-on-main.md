**Their words:**

are these all fixed on main: the letter case finding with the proposals and bash own-files cases, and store.add writing state.json without the lock? name any still open, build nothing yet

**What I did:**
- Checked main as pushed: 64f9ecb on GitHub, the same as the local main. I read its committed code with `git grep` and ran two probe scripts against a clone of 64f9ecb on this Mac. Nothing in the repo was changed.
- Fixed on main (patch one, landed in 643bb3e):
  - `store.add` reads and writes under one lock, taken once;
  - the path-guard glob, the file-tool own-files check and the pending-line deny in proposals ignore case where the disk does. The tests pinning these are on main.
- The Bash own-files check also ignores case on main. The probe found every `rm .Claude/…` and `.CLAUDE/Rules/NSIT/…` form refused. So the patch-one reviewer's note that it didn't was wrong, and my DECISIONS line repeating that note is wrong too.
- Still open, from the probes:
  - the shell-write refusal before a call (`shellwrite`, landed after patch one) matches exact case: `echo x > Vendor/a.js` under `Edit(vendor/**)` was not refused;
  - a path whose project-folder part is in other capitals reads as outside the project, so no check applies (a known limit in DECISIONS);
  - the after-call shell-write check (shellwatch) compares with exact case (a known limit, from the review note; not probed).

**Files changed:** this entry. In the shared trials folder: a clone `main-64f9ecb`, and two probe scripts and their temp folders in `case-probe`.

**Where it stands:** answered; nothing built, as asked. Waiting on the person for which of the open items to fix, the DECISIONS correction, and the reviewer.md line.
