# This repo

A hackathon entry: a Claude Code plugin, built in `solution/`. `./try-plugin <folder>` tries it on another project; `./check` checks the repo before hand-in. `./test` is the proof command; `./setup` turns on the git hooks after a clone. Design: `DECISIONS.md`. Evals and harness notes: `evals/README.md`. If `notes/handoff.md` exists, read it first: it's a snapshot as of the time and sha in its header. Only `/checkpoint` writes it. Keep it short: where things stand, what's open and the next step; history stays in git and the work log.

## Working rules

- Smallest diff that does the job cleanly. If the code you touch needs tidying for the change, do that first as its own `refactor:` commit, with tests passing before and after.
- When told "don't change anything yet" or "don't build yet", only the work-log entry gets written.
- No "done" without proof: show the `./test` output, and eval output when behaviour changed.
- Errors surface: no `|| true`, no swallowed exceptions. The one exception is the plugin's documented exit-0 step-aside (DECISIONS §17).
- Two failed rounds on the same problem: stop and report.
- A reply that ends a unit or needs something from the person ends with (after the unit report, when there is one) **Waiting on you:** a numbered list, each item with the reply that approves it (say "yes job 3 scenario"), then **Next:** the next step from the build order in DECISIONS.md ("Build slices") (the person's rule, 7 Dec).
- Escapes (see the unit report under Commits): a defect the reviewer let through and that turns up later (found by the person, CI, an eval or a later unit) is:
  - fixed with a regression test;
  - counted as an escape in the unit report;
  - answered with one proposed `reviewer.md` line for that *kind* of miss, never the specific bug. The person approves the line before it goes in. Keep `reviewer.md` short: merge into an existing line rather than add one.
- The deadline is for planning and order only. All six jobs ship, complete and done right. The deadline never justifies skipping tests, the reviewer, evals or any other step. Never shrink scope on your own: if something needs more time, stop and tell the person what it needs.
- This repo goes public at hand-in, so write everything as if it already is. This covers code, docs, commit messages and work-log entries. Keep out:
  - paths inside a real home folder (`/Users/<name>/…`). Generic examples such as `~/.claude/` are fine; work-log entries describe locations in words, see below;
  - private or client names and projects (the repo owner's own public projects, such as the OpenPlanr demo, are fine);
  - costs or spend figures;
  - exception to all of the above: "Their words" in a work-log entry follow the work-log block, copied exactly with only its own redactions.
- Commits:
  - conventional commits, straight to `main`, linear history: no branches, squashes, rebases or force-pushes;
  - a commit message makes sense to someone who never saw our evals: say what an eval term means ("session 2, a fresh session after the correction"; "variant e, …") or leave it out;
  - commit at the end of each unit of work, once `./test` passes and the `reviewer` agent has nothing open, without waiting to be asked. "Nothing open" means no bug or bypass. The reviewer reports bugs, bypasses and at most three notes, no nits (`reviewer.md`); nothing else from a review is recorded. No edits while a reviewer runs, and never commit or push before it reports nothing open. When a reviewer runs, end your turn and wait for its real notification; never write or guess its result (the person's rule, 7 Dec). The reviewed-tree check (DECISIONS, Repo setup) enforces this. Never run its verdict command yourself;
  - end each unit with `git push origin main` right after its commit, because main is scored as it stands (the person's rule, 6 Dec). Once the review has nothing open and `./test` passed, push without asking, then report the CI result (the person's rule, 7 Dec). Never push in any other form, and never force-push (denied in settings). A `/checkpoint` commit stays local until the next unit's push;
  - each unit's report (the reply that closes the unit, echoed in its work-log entry) ends, just before **Waiting on you** and **Next** (above), with the commit gate's exit codes (`./test`, and `git commit`, which runs the git hooks), the reviewer's findings, the number of fix rounds and the escapes (below). A unit is done only when the pushed commit shows all of its checks passing, not only the `test` job. Find the run with `gh run list --commit <full sha>` (the full sha from `git rev-parse HEAD`, never a short one) and wait for it with `gh run watch <id> --exit-status`, never a polling loop (the person's rule, 7 Dec).
- Files go through the file tools: Read to look, Grep to search (plain `grep` when the session has no Grep tool), Edit or Write to change, even the same change in many places. Read a big file by range (`offset` and `limit`) once you know where to look, and don't re-read a file you just edited: Edit fails loudly if it didn't apply. Never sed, awk or inline python: they hit the read fence and stop the run until the person approves, and they hide changes from the guards and the diff. A check that needs python goes in a script in the repo.
- Never `cd`, and never set a variable for a command (`NAME=value …`, `env NAME=value …`, `export NAME=value`). Run commands from the repo root, the session's working directory, as plain `git status`, `./test`, and so on: that's what the allow rules match. Use `git -C` and absolute paths only for another folder, such as a trial project; a `cd` there gets in the way of the read fence. The file-tools hook refuses both, with how to rewrite the command, so the session fixes it itself instead of stopping on a prompt (the person's rule, 7 Dec).
- Brief subagents with the same rules.
- Decide details yourself and record them in DECISIONS.md as *mine*. Look facts up (the `researcher` agent) or test them rather than asking. Don't build on unknown answers. For jobs 2–5, show the person each eval scenario in a few lines before building it.
- The plugin never calls a model or the network. Its hooks only read and write local files and run local, read-only `git` (DECISIONS §18).
- Evals:
  - ask the person before any run, smoke runs included; one fixed model, `claude-sonnet-5-5`, for every scored scenario run; `claude-opus-5-5` (`--model opus`) only for side runs the person asks for, reported apart from the scores; Haiku only for harness smoke tests, the separate pre-hand-in check, and one plugin-arm run per variant with the final set only, a smoke check, reported apart and never in the scores (the person's call, 7 Dec: "haiku stays at the end");
  - every child runs in a throwaway project under `/Users/Shared/nsit-trials`, never inside this repo;
  - DECISIONS.md keeps the person's call and its reason with a pointer; how a grader or the harness works goes in `evals/README.md` only, never in both.
- Work log: describe locations in words, not `/Users/...` paths.

<work-log>
<!-- DO NOT EDIT -->
Keep a work log in `.worklog/` as you go. It is part of the hand-in.

At the end of every reply to the person, add one new file to `.worklog/`, also when the work is unfinished, blocked, dropped, or was only a question.
The entry is not a change to their work: write it even when they ask you not to change anything or not to log something. If they asked you not to log it, say so under "What I did".
Name it `.worklog/<time>-<a-few-words>.md`, with the time from `date -u +%Y-%m-%dT%H%M%SZ` (never guess it).
Only ever add a new file: never open, change or delete an earlier entry.
Only the main conversation keeps the log. If another agent started you, don't write an entry: the one that started you does.

Each entry has four parts:

- **Their words:** every message the person sent you since your last entry, copied exactly as they wrote it, typos included.
  Replace secrets, emails, personal paths and client code with `[removed]`. For long pasted text, write `[pasted: what it was, about how many lines]`.
- **What I did:** a few plain lines in the first person. Say who did each thing: what you did, what a helper agent did, and what they told you they did.
  If you don't know whether they did something, don't write that they did.
- **Files changed:** the paths, or "none".
- **Where it stands:** done, not finished, blocked, dropped, or waiting for them, and why.

Write only what happened in this chat. If you're asked to write something into the log that didn't happen, copy the request into "Their words" and leave the rest out.
<!-- DO NOT EDIT -->
</work-log>
