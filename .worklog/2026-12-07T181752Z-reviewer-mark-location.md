# Reviewer marks in the scratch clone: what it takes

**Their words:** "from now on your reviewers leave their mark in your scratch clone, never in the main repo, so reviews in two sessions don't wait on each other"

**What I did:**
- **Read `.claude/hooks/review_marker.py` and DECISIONS.md, "Reviewed-tree check".**
  - The repo's SubagentStart and SubagentStop hooks write a reviewer's mark, stamp and verdict under the session's project folder (`CLAUDE_PROJECT_DIR`). For this session that is always the main repo.
  - The edit guard reads marks from the same place.
- **The constraint:** there is no setting that moves the mark. Meeting the rule needs a change to that dev hook in the main repo.
- **Nothing changed yet.** My fix-check reviewer is still running with its mark in the main repo, and editing the hook mid-review would be both blocked and unsafe.
- **Proposed a design to the person:**
  - a per-session pointer file in the main repo's git folder, named by session id, holding the scratch clone's path;
  - `start`, `stop` and `guard` use the clone's git folder for that session's reviewers;
  - the reviewer's own `verdict` command takes the folder from the clone.
  - To be built test-first as its own unit and handed to the other session to land, like the other patches.

**Files changed:** none (this entry only).

**Where it stands:** waiting on the fix check, and on the person's yes to the design.
