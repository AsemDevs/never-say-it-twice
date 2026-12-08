# Handoff

- The snapshot is `notes/handoff.md`. It stays there: a checkpoint commit may only add or change that file and add `.worklog/` entries (DECISIONS, "Repo setup", "A checkpoint").
- Only `/checkpoint` (`.claude/skills/checkpoint/SKILL.md`) writes it. Its header gives the time and the sha it was written on top of.
- Compare that sha with `git log -1`: commits after it are not in the snapshot, so read their messages too.
- Keep it short: where things stand, what's open and the next step. History stays in git and the [work log](worklog.md).
