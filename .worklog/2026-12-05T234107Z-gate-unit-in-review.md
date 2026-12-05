# Commit gate set apart and in review

**Their words:**

> commit each step as soon as it passes review before starting the next the gate refuses untracked files so piling steps up means one big commit land the commit gate now.

> keep the haiku pass in the build order, labelled as a separate check before hand-in, not part of the scores.

**What I did:**
- **Docs lookup.** A docs helper agent confirmed `disable-model-invocation: true` for user-only skills, the installer's version argument and the agent `hooks` format. I checked locally that `claude plugin validate` passes with an empty, logged-out profile, so CI needs no login.
- **Reviewer re-check.** The helper reviewer agent confirmed the `-a` commit fix and most earlier fixes. It reported that git_guard refused multi-line commit messages, that the reviewer's own guard refused `git -C`, and more ways around git_guard. I fixed the two bugs and closed the specific bypasses it named: wrappers, `sh -c`, `GIT_CONFIG_*`, aliases, `chmod` on the hooks, `archive -o`. Every fix has a test.
- **Setting the gate apart.** To land the commit gate on its own, I stashed the later steps (agents, skill, evals, CI, docs, owner name) with `git stash`. `./test` passes on the gate unit alone.
- **Review of the unit.** I started the new `reviewer` agent on it; the review is still running.
- **Haiku pass.** Noted the person's call on it. DECISIONS.md is in the stash, so the edit comes with the docs step.

**Files changed:** .claude/hooks/git_guard.py, .claude/hooks/reviewer_bash_guard.py, tests/test_dev_hooks.py, test. The later steps' files are set aside in a git stash, not lost.

**Where it stands:** waiting for the reviewer on the commit-gate unit. The commit follows once it's clean, then each later step gets its own review and commit.
