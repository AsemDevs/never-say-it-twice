**Their words:**

> read through DECISIONS.md, a few things to fix before the build checks. for the open questions at the end, let's not build around answers we don't have, you judge them. write what we don't know and how we handle each case. python3 we can count on, but keep the clean step aside if it's missing. the typed acceptance is too loose, a yes meant for something else could change CLAUDE.md, so only count a short yes right after the proposals. for the python3 check use python3 -c '' with a timeout, not the xcode-select guess, and add it to the build checks. and when a rule is about an action, ask claude for a guard, otherwise job 6 never catches it. then run the build checks on the same model you're on, not haiku, under /Users/Shared with the profile set. show me what you find, then commit.

**What I did:**

- I edited DECISIONS.md:
  - Replaced the Slack questions with a table of what we don't know and how the design handles each case.
  - Python 3 is counted on, with a clean, visible step-aside if it's missing.
  - The launcher checks `python3 -c ''` with a timeout. macOS has no `timeout` command, so it runs the check in the background and kills it.
  - Typed acceptance is now only a short yes on the very next prompt after the proposals, plus exact `accept N` / `reject N`.
  - Action rules must come with a guard, asked for by the reminder and the Stop backstop.
  - Added build check 6 for the launcher.
- I built a throwaway probe plugin and project in a folder under the shared users folder. I ran all six build checks on Opus 5.5 with the profile passed from the environment: `-p` runs, and interactive runs through tmux in default permission mode, where I accepted the folder-trust prompt.
- All six checks passed. Two findings changed the design, and I wrote them into DECISIONS.md:
  - Adding to a rule file that already loaded reaches Claude as a "file changed on disk" notice with the raw text, so hidden HTML comments show. Rule files will be written once per turn.
  - After a "yes" meant for something else, the hook correctly did nothing, but Claude tried to apply the proposal itself with Edit. I declined that diff prompt. A PreToolUse guard will now block Claude's edits to lines with a pending proposal unless the proposal was raised that turn or the user names it.
- Other findings: read-only Bash (`ls`) ran in dontAsk mode; a denied tool call fires no PostToolUse or failure event; the missing-Python notice shows interactively but in `-p` only in stream-json output.
- I deleted the probe folder and four empty probe data folders in the profile's plugin data folder, and checked they were gone. `./check` passes the secret and privacy checks.
- I committed DECISIONS.md and the work log entries on a new branch, `decisions`, because the repo was on main. It can be fast-forwarded onto main without rewriting history.

**Files changed:** DECISIONS.md, plus the work log entries committed with it

**Where it stands:** Done. The build checks pass, and DECISIONS.md and the log are committed on the `decisions` branch. Waiting for them to review and say whether to fast-forward main and start building.
