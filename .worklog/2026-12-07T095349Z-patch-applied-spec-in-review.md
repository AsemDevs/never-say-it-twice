**Their words:**

> job 6's runs are done, apply the patch and move the spec

Answer to my question on how `notes/spec.md` goes in: "Own docs commit first".

**What I did:**

- **The patch:** the head had moved to `685fe16`, job 6's results commit. The scrubber patch still applied cleanly, and `./test` passed here with it.
- **The spec:**
  - I copied it into `notes/spec.md`;
  - I added what I settled while building the staged job 2–5 files;
  - I redid the estimates from job 6's real time: about 1 h 40 min, from 08:05 to 09:44 UTC. The new total is about 15 h of work.
- **The hook:** the pre-commit hook refuses commits while untracked or unstaged files exist, so an uncommitted spec would block every commit. I asked you, and you chose a docs commit of its own first.
- **For that commit:**
  - I stashed the three scrubber files (the patch is also saved in the scratch folder);
  - I staged `notes/spec.md` and the job 6 session's four new work-log entries;
  - `./test` passed on that tree.
- **The review:** I started a fresh reviewer on the spec commit. It is running, and I have no result yet.

**Files changed:** `notes/spec.md` (new, staged), this entry. Stashed: the scrubber changes to `DECISIONS.md`, `solution/hooks/nsit/scrub.py` and `tests/test_plugin_scrub.py`.

**Where it stands:** waiting for the reviewer.
- If nothing is open: commit the spec, bring the scrubber changes back, `./test`, a fresh reviewer, commit.
- Then push both commits with your approval.
