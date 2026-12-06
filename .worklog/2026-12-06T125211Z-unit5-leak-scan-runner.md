# Unit 5, part 1: the runner's own leak scan, and seeing the plugin work

**Their words:**

> read the handoff and do unit 5 as in the slice 1 plan there. the smoke run only counts if we see it work end to end: a note saved with a prompt_id, the reminder printed, a rule written, and that rule loaded in session 2. if prompt_id is missing on the prompt hook, stop and tell me first also make the runner do the leak scan itself after every run it already holds the key, so check results, the trial folder and the transcripts for it and fail the run naming the file. my manual scan stays as a backstop. if a variant fails tell me why, dont change the variant wording or the word list

**What I did:**

- I read the handoff and ran `./test` (green). I asked the advisor how to order the work. Its advice: build the scan first, keep the key out of Python, and ask before each run.
- The researcher agent reported from the docs:
  - `--include-hook-events` puts each hook's stdout and stderr in the stream as `hook_response` events, but not the hook's input;
  - an `InstructionsLoaded` hook reports rule loads, with `load_reason` `path_glob_match`. Whether it fires in `-p` is undocumented;
  - `prompt_id` is a common input field.
- I changed `evals/run`:
  - **Leak scan after every run, the crashed and invalid ones too.** It covers the results, the trial folder, the profile's transcripts and (when present) its plugin data. It fails the run naming each file. A scan that can't run also fails the run.
  - **The runner still never holds the key:** the helper's output goes into `grep` inside one `sh`. So "it already holds the key" wasn't quite so: it only ever checked that the keychain item exists.
  - **`CLAUDE_CONFIG_DIR` must be absolute** before a run starts.
  - **Observability:** `--include-hook-events`, plus a harness-only `InstructionsLoaded` observer (`cat >&2`), in both arms.
  - **Prompt notes:** the plugin's note is copied per turn to `notes/turnN.json`, because the hook events don't carry `prompt_id`.
- I added tests, and updated `evals/README.md` and DECISIONS ("Slice 1's harness", *mine*).
- The reviewer agent made 3 rounds and I made 2 fix rounds:
  1. A pre-scan summary marked valid, the wrong problem printed on stderr, names lost on grep exit 2, a stale note copy, test gaps, doc nits.
  2. The pre-scan record's problem was empty.
  3. Nothing open.
- I committed `36d68d2` and pushed it with the person's approval at the prompt. CI on the full sha passed all 3 jobs.
- I ran the smoke run's `--dry-run` only. No eval has run.

**Files changed:** `evals/run`, `tests/test_evals_run.py`, `evals/README.md`, `DECISIONS.md`, and the earlier checkpoint entry, committed with it.

**Where it stands:** waiting for the person to OK the Haiku `--smoke` run of variant a. Commit gate: `./test` exit 0, `git commit` exit 0 (hooks ran `./test`), push exit 0, CI 3/3 passed. Reviewer: nothing open after 2 fix rounds. Escapes: 0.
