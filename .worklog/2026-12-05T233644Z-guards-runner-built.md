# Guards, runner and docs built, waiting on review

**Their words:**

> add the .gitignore now, before the first commit, so the pycache files never get staged.

(Answers to my questions: on the read fence, "delete it, it's a test child's run and isn't committed. and run every child in a throwaway project under /Users/Shared/nsit-trials, never inside our repo, so it can't load our CLAUDE.md and write to our work log again."; on the stray entry, "i'll delete it myself. and run every child in a throwaway project under /Users/Shared/nsit-trials, never inside our repo, so it can't load our CLAUDE.md and write to our work log again.")

> for the read fence: permissions layer only. blockReadsOutsideWorkingDirectories with the trials folder as a working directory, no sandbox, and note in evals/README.md that it's best-effort against bash.

> two rules for CLAUDE.md, and brief subagents the same way. change files with Edit or Write, not python or sed through bash, so the guards and the diff see every change. and no cd in compound commands, use git -C and absolute paths, since the read fence asks me every time.

**What I did:**
- **Probes.** I ran the probes with cheap Haiku child runs.
  - Passing the eval key to each child through an `apiKeyHelper` in `--settings` works: the child reports the helper as its key source. A bad key hangs rather than falling back to the login.
  - `--max-turns` works even though `--help` doesn't list it.
  - The Bash sandbox read fence failed twice: re-allowing the project under a denied home folder had no effect. Under the two-rounds rule I stopped there, and the person chose the permission-setting fence only.
- **A stray entry.** One probe child, started inside this repo, wrote its own work-log entry. The person said they'd delete it, and it is gone now. The person also set the rule that children only ever run in throwaway projects under the shared trials folder.
- **What I built:**
  - `.gitignore`, `./setup`, `./test`;
  - git hooks: pre-commit checks main, a clean tree, the work-log block, append-only entries and `./test`; commit-msg checks conventional commits;
  - Claude-side guards: the work-log block, untested stops, risky git flags, and a Bash allowlist for the reviewer;
  - the reviewer and researcher agent files;
  - the eval runner and key helper;
  - CI with separate test and check jobs;
  - the `/checkpoint` skill;
  - the owner name;
  - the docs move: rules into CLAUDE.md, harness notes into the evals README.
- **Review.** A helper reviewer agent reported 11 problems. The worst was that commits with `-a` failed, plus ways around the guards. I fixed them and sent the fixes back to it for a re-check, which is still running.
- **Smoke run.** A two-turn Haiku smoke run of the runner was valid and billed through the helper. A scan found the key in no file in the repo, the trials folder or the profile transcripts.
- **How I changed files.** Several earlier fixes this turn were made with Python run through Bash. After the person's rule I switched to Edit and Write only.
- **Docs lookup.** A docs helper agent is checking the skill frontmatter field and the CI installer's version flag; no answer yet.

**Files changed:** .gitignore, setup, test, .githooks/pre-commit, .githooks/commit-msg, .claude/settings.json, .claude/hooks/ (fingerprint.py, worklog_guard.py, untested_stop.py, reviewer_bash_guard.py, git_guard.py), .claude/agents/reviewer.md, .claude/agents/researcher.md, .claude/skills/checkpoint/SKILL.md, evals/run, evals/keyhelper.sh, evals/README.md, tests/test_dev_hooks.py, tests/test_evals_run.py, .github/workflows/ci.yml, pyrightconfig.json, CLAUDE.md (rules above the work-log block), DECISIONS.md, .claude-plugin/marketplace.json.

**Where it stands:** not finished. Everything is uncommitted and `./test` passes. I'm waiting for the reviewer's re-check and the docs answers before committing. Still to check in a fresh session: the reviewer's agent-level hook, the push prompt, and the `/checkpoint` refusal. The fresh-clone gate test and the CI push (which needs the person's OK) come after the first commit.
