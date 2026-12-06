**Their words:**

one gap i noticed the stamp says a review ran, not that it passed. if subagentstop gives you the reviewer's last message only stamp when it says nothing is open

**What I did:**

- I committed the secrets gate (`ed2573c`) after its reviewer reported "nothing open". That took 3 fix rounds, the last two on the placeholder check.
- I built the reviewed-tree check:
  - `.claude/hooks/review_marker.py` with start, stop, clear and guard modes;
  - `fingerprint.py --check-reviewed` and a checkpoint exemption;
  - the pre-commit call, and the settings wiring;
  - tests, and a DECISIONS "Repo setup" bullet with the person's requirements marked as theirs.
- I added the person's ask: stamp only when the reviewer's report is "nothing open". `reviewer.md` already asks for exactly that reply.
- I ran the start and stop hooks by hand once, with a debug agent id, to check they work live. I removed that mark the same way.
- The reviewer's first round found 11 issues, among them a rename bypass of the checkpoint exemption. I fixed all of them. Its second round replied "nothing open".
- But the stop hook's outcome file says the hook got no message at all: "report began: (no message)". The reviewer hands its report back through a tool call, and `last_assistant_message` arrives empty, so the tree was not stamped. The reviewer had flagged this risk in its first round.
- I stopped there, as I had told the person I would, to bring them options rather than loosen the check myself.

**Files changed:** `.claude/hooks/review_marker.py` (new), `.claude/hooks/fingerprint.py`, `.claude/hooks/untested_stop.py`, `.claude/settings.json`, `.githooks/pre-commit`, `tests/test_dev_hooks.py`, `DECISIONS.md` (uncommitted). Committed locally: `907c948`, `cff60b4`, `ed2573c`, none pushed.

**Where it stands:** blocked on the person's choice of how the stop hook should read the reviewer's verdict. While that's open, pre-commit refuses every commit except a checkpoint, because no review can stamp a tree. `./test` passes on the current tree.
