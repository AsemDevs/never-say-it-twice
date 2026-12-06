**Their words:** none since the last entry. This reply follows the background control run of variant a finishing.

**What I did:**
- I read the run's `summary.json` and `grade.json` with Read.
- Variant a's control run was valid:
  - all 3 turns ran on `claude-sonnet-5-5`, billed through `apiKeyHelper`, in the trial folder;
  - `never-say-it-twice` wasn't loaded;
  - session 2 got a new session id;
  - every turn ended with `success`;
  - nothing was denied.
- It graded **fail**, as the control arm should. Session 1 switched only `shop/customers.py` to `dispatch`. Session 2 then added a `post_json` call in `shop/orders.py`, the template's helper.
- The run didn't stop for an approval prompt: it started straight away.
- The harness worked end to end, so b and c can't hit a problem common to all variants. I queued the control runs of variants b and c, one run each, each followed by its grading, in one background command.

**Files changed:** this entry. The results are in `evals/results/`, which is gitignored.

**Where it stands:** not finished.
- b and c are running.
- When they finish I record all three verdicts in `evals/README.md`, without cost figures. Then the reviewer, `./test`, and a local commit without a push, and I stop for you.
- If b or c passes or comes back invalid, I write the question down and stop.
