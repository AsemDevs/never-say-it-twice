# Eval rules

These load when Claude works on files in `evals/`. The top `CLAUDE.md` keeps the one rule a run can't wait for: ask the person first.

- Ask the person before any run, smoke runs included.
- Models:
  - one fixed model, `claude-sonnet-5-5`, for every scored scenario run;
  - `claude-opus-5-5` (`--model opus`) only for side runs the person asks for, reported apart from the scores;
  - Haiku only for harness smoke tests, the separate pre-hand-in check, and one plugin-arm run per variant with the final set only, a smoke check, reported apart and never in the scores (the person's call, 7 Dec: "haiku stays at the end").
- Every child runs in a throwaway project under `/Users/Shared/nsit-trials`, never inside this repo.
- DECISIONS.md keeps the person's call and its reason with a pointer; how a grader or the harness works goes in `evals/README.md` only, never in both.
