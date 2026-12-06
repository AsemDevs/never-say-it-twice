# Unit 4: hooks wired in, plus the grader fields, pushed

## Their words

> read the handoff and do unit 4 as in the slice 1 plan there. researcher first on the hook input and output. ask me before any eval run

> the ci already done, all 3 ci checks, stop the watch and finish unit 4 report, the watch never matched because gh run list --commit needs the full sha, not a short one. use git rev-parse HEAD from now on. no claude.md change for this

## What I did

- I read the handoff and briefed the `researcher` on the hook docs. It reported that:
  - Stop's input has `last_assistant_message`, so there's no transcript fallback;
  - UserPromptSubmit's plain stdout on exit 0 is added to Claude's context;
  - Claude never sees an exit-0 hook's stderr;
  - `prompt_id` is a common field that can be absent;
  - `CLAUDE_PLUGIN_DATA` and `CLAUDE_PROJECT_DIR` are exported to plugin hooks, and `timeout` is in seconds.
- I wrote `tests/test_plugin_hooks.py` first and saw it fail (exit 127, no launcher yet). Then I wrote `hooks.json`, `run.sh` and `nsit/main.py`.
- Before that, I renamed the store's private atomic writer to `write_file` in its own `refactor:` commit, with `./test` passing before and after. To keep the gate's clean tree, I set the new files aside with `git stash` while doing it.
- I checked two tests against broken copies of the launcher in the scratch folder. Without the subshell, a "Killed: 9" line appears. Without `-I`, a planted `json.py` is loaded. The real launcher does neither.
- The `reviewer` took 4 rounds on the hooks (3 fix rounds):
  - an unchecked note date reaching the rule file: the store now checks it itself;
  - a session id with a trailing newline;
  - the crash branch never tested;
  - `prompt_id` shape: I first added a shape check, the reviewer showed it rested on an unseen format, and I reverted to any non-empty string;
  - a lone surrogate failing a write midway: `write_file` now replaces it;
  - nits: an absolute data folder, the import guard, the launcher limit 1–9, and DECISIONS wording.

  Then nothing was open. The crash test is now in process, because no natural crash is left.
- For the grader commit I wrote the tests first. A fresh `reviewer` found that `./try-plugin`'s preamble lines would crash the grader on every plugin-arm run that keeps a rule. I reproduced that red in the tests, then fixed it, along with a cut-off timeout line, missing transcript data being read as "no touch", `**` inside a name, docs and naming. After 2 fix rounds it reported nothing open.
- I ran the touch reader on a real control transcript and on a real plugin-arm transcript with the preamble. Both parsed. The three control runs still grade `fail`.
- I pushed with the person's approval. My CI watch used a short sha and never matched; the person stopped me and confirmed CI. I then checked the run on the full sha myself: all 3 jobs passed.
- No eval was run.

## Files changed

- `solution/hooks/hooks.json`, `solution/hooks/run.sh`, `solution/hooks/nsit/main.py` (new)
- `solution/hooks/nsit/store.py`
- `tests/test_plugin_hooks.py` (new), `tests/test_plugin_store.py`, `tests/test_evals_grade.py`
- `evals/grade.py`, `evals/README.md`
- `test`, `DECISIONS.md`
- `.worklog/2026-12-06T102854Z-checkpoint.md` (an earlier entry, committed unchanged)

## Where it stands

Done. Commits `c17c1b1`, `8bfcd21` and `5f92b6a` are pushed, and CI on `5f92b6a57e72f33e54d01b4714f08af0c61ce0b4` passed all 3 jobs: test on ubuntu-22.04 with Python 3.8, on macos-latest and on ubuntu-latest.

Unit report:
- Gate: `./test` exit 0 and `git commit` exit 0, for each of the three commits.
- Reviewer: nothing open on both commits.
- Fix rounds: 3 on the hooks, 2 on the grader.
- Escapes: 0.

Next is unit 5. Every eval run waits for the person's go-ahead, including the Haiku smoke run.
