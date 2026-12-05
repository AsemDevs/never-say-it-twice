# Evals committed, CI in review

**Their words:** (no new messages since the last entry)

**What I did:**
- **Evals review.** The `reviewer` agent reported 11 issues in the evals unit, among them:
  - a key-shaped test string that fails `./check`'s secret scan;
  - a stale staged README row;
  - variables like `ANTHROPIC_BASE_URL` passing through to the child;
  - no check of the model actually used, the session or failed turns;
  - weak limit validation;
  - a timeout crash and stray processes.
- **Fixes.** I rewrote the runner to fix them:
  - drop credential and endpoint variables;
  - refuse risky template settings;
  - check the keychain item exists before starting;
  - quote the helper path;
  - validate limits before creating any folder;
  - check model, session and result per turn;
  - kill the whole process group on timeout;
  - always write the summary.

  I updated the tests and the README. The README now says plainly that limits apply per turn and that a child could read the keychain itself.
- **Proof.** A Haiku smoke run was valid: both turns were billed through the helper and the second resumed the first's session. The leak scan was clean, `./test` passed and `./check`'s secret scan passed. I deleted the trial folders. Commit: `643a551`.
- **CI.** I restored the CI workflow from the stash. The `reviewer` agent is checking it for anything that would fail on GitHub runners.
- **Paths in old entries.** `./check` warns that three work-log entries contain a shared-folder path, partly quoted from the person's own words. Earlier entries can't be edited, so new entries describe it in words.

**Files changed:** evals/run, evals/keyhelper.sh, evals/README.md, tests/test_evals_run.py (committed in 643a551); staged: .github/workflows/ci.yml.

**Where it stands:** not finished. Waiting for the CI review. /checkpoint, docs and owner name are still in the stash.
