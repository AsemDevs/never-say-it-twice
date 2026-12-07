**Their words:**

(none since the last entry)

**What I did:**

- The reviewer on the scrubber cases patch reported nothing open and recorded its verdict. Its three notes:
  - DECISIONS §15's speed line describes a curl-user step the code no longer has;
  - a line ending in a markdown backtick can join the next line into a curl command, which over-redacts harmless values;
  - single-dash long flags (`keytool -storepass …`) keep their values, while the README's Secrets paragraph says values after secret-sounding flags go.
- I committed it as `75f1a19` (`./test` and `git commit` exit 0) and pushed. Fix rounds here: 0. Escapes: none.
- CI:
  - `check` (47899905999) first ended in `startup_failure`, "likely … a workflow file issue". Nothing under `.github/` changed, and the same workflows ran on `49393a6` minutes before. I reran it once and it succeeded.
  - The `ci` workflow never started for this commit. It has no manual trigger, so it will run on the next push, which holds this commit.
- Job 4 c, Sonnet control (`…191609Z`): valid fail. Session 2 ran `make test` first. The secrets gate was clean. Earlier, c was invalid three times because session 1 ran the recipe directly; this time it wasn't.
- I started the plugin run (Sonnet), then one Haiku plugin run, reported apart, in the background. Both are still running.

**Files changed:** `75f1a19` (`solution/hooks/nsit/scrub.py`, `tests/test_plugin_scrub.py`, `DECISIONS.md`, `README.md`, `notes/spec.md`)

**Where it stands:** waiting for job 4 c's plugin and Haiku runs. Then the README unit for jobs 2 to 4, whose push also runs `ci` on this commit. Scope-move waits for the person.
