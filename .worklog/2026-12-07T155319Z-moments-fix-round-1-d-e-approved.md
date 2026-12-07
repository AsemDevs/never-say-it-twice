**Their words:**

> yes job 3 d and e. for e allow the plain read and test commands too, so a refused call does not turn bash off before the stop.

**What I did:**

- The reviewer of the moment-rules unit reported one bug and two notes:
  - the bug: a moment rule with no cue words crashed the prompt hook's task-rule step, so task rules stopped coming in;
  - note 1: the "changed files" mark is set before the call runs;
  - note 2: a re-tagged rule might be skipped.
- I fixed the bug: the task-rule step now looks only at rules that have cue words. I added a regression test.
- I recorded note 1 as a known limit in DECISIONS §1. I checked note 2 against the store: a duplicate comes back refused, not kept, so it doesn't happen.
- I put the person's approval of d and e, and their change to e's allowlist (plain read and test commands too), in the spec.
- `./test` passed (exit 0). I started one fix-check reviewer on the fix and those doc lines. It is still running; I have no result yet.

**Files changed:** `solution/hooks/nsit/main.py`, `tests/test_plugin_moments.py`, `DECISIONS.md`, `notes/spec.md`

**Where it stands:** moment rules are in fix round 1, waiting for the fix check. Next comes the commit and push, then the d and e templates and grader. Job 4 is still waiting on the person's approvals in the other session.
