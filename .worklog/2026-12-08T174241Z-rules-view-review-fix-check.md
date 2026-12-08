**Their words:**

(none since the last entry)

**What I did:**

- The stand-in review reported nothing open, with three notes. It said it re-ran the bar test against the unchanged 03ba7ff hook and it passed, that the clone's `./test` passed, and that `./check` gave no FAIL and one WARN about older work-log entries.
- Note 2 (the README said a `yes` after the table doesn't apply a proposal, but a table naming "proposal N" would reopen the window): I fixed the sentence in the clone to say only that the command closes the window with nothing applied, and to type `accept N`.
- Note 1 (if Claude Code trims a leading space or ignores case when it picks a skill, the hook would miss that line): it needs a Haiku probe. Listed for the person's yes.
- Note 3 (the skill's `ls` is relative): left as is. The pointers in `project.md` still name every scoped area file.
- I didn't run `./test` in this checkout: it holds another session's unreviewed README and DECISIONS changes, and a run would record them as tested.
- The clone's `./test` passed after the fix. I rewrote the patch (sha256 2440c3dd…) and started a fresh stand-in to check that one fix. It is still running.

**Files changed:** this entry. In the clone: README.md. In the shared trials folder: the patch.

**Where it stands:** waiting for the fix check, and for the person's yes on the probe.
