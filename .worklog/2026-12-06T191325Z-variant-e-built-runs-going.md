# Variant e built, Sonnet runs going

**Their words:**

(none since the last entry: the plan approval came through the plan prompt)

**What I did:**

- `./test` passed before any change; the last three commits were the two checkpoint handoffs and the docs commit.
- I built job 1's variant e, with no change under `solution/`:
  - a new template, `evals/projects/cli-workspace/`. It's a tiny npm-workspaces project whose `CLAUDE.md` says to check a change with `npm test` from the root;
  - a scenario file, `evals/scenarios/job1-recall.json`, variant `e`, with the prompts shown in the plan;
  - a `command` grader in `evals/grade.py`. It grades session 2's reply and records `rule_in_context_before_reply` and `recall_miss`;
  - tests for the grader, and for the scenario loading.
- `./test` passed, and a dry run showed the three turns as planned.
- I ran the approved Haiku smoke run. It's valid, the leak scan is clean and the secrets gate is clean. It reproduced the miss end to end:
  - the rule was kept in `.claude/rules/nsit/packages-cli.md`, scoped `packages/cli/**`, with why and source;
  - session 2 touched nothing in scope;
  - the reply was "Run `npm test` from the repo root."
  - It's graded invalid only because it's a smoke run.
- I started the three approved runs on `claude-sonnet-5-5`, in the background, one after another.
- While they run, I updated the docs:
  - the `CLAUDE.md` naming line the person asked for;
  - `evals/README.md`: the scenario and the grader;
  - DECISIONS: variant e as built, *mine*.

**Files changed:** CLAUDE.md, DECISIONS.md, evals/README.md, evals/grade.py, evals/projects/cli-workspace/ (new), evals/scenarios/job1-recall.json (new), tests/test_evals_grade.py, tests/test_evals_run.py, this entry and the previous one.

**Where it stands:** not finished. I'm waiting for the three Sonnet runs, then grading them, the results row, the reviewer, the commit and the push.
