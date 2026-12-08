**Their words:**

write a handover entry for a fresh session: the comments pass, where its patch and proof script are, what its landing review may still ask, and both spec fixes as landed. then stop

**What I did:**

- I checked main: both spec fixes landed (`52fa66c`, `3e88fa7`), and so did the README pass (`a2ae33a`) and the results patch (`ebde9aa`). No .py file under solution/ or tests/ changed since `6f7dbd6`, and comments.patch applies cleanly to `3e88fa7`.
- I wrote this hand-over, below, and stopped.

**Files changed:** this entry only.

**Where it stands:** stopped, at the person's word. The comments pass is next in the landing session's queue.

---

## Hand-over for a fresh session (8 Dec, 17:52 UTC; main at `3e88fa7`)

### How a unit is built here

- Never edit, test or probe in the live checkout: it holds the landing session's work. When the Stop hook asks for `./test` there, decline, and say only work-log entries changed.
- Clone with the plain URL, `git clone -q https://github.com/AsemDevs/never-say-it-twice.git <scratch folder>/<name>`, never a `gh` lookup inside the command.
- Tests first, then `./test` in the clone. It passes six of seven checks in a clone: "git hooks are on" can't pass there, and setting the hooks path in a clone is refused. The person said to send with six of seven.
- Reviews: a general-purpose agent briefed with `.claude/agents/reviewer.md`, working only in the clone or the scratch folder. Never start the `reviewer` agent in the live checkout. The landing session's review is the real one (the person's call).
- Put the patch, its sha256 and a README in the shared trials folder, in a folder named for the unit, and hand it to the session "slice 3: spec gaps and job 3" by SendMessage. It lands, commits, pushes and reports.
- For tmux screen runs, use the scratch scripts tmux-start.sh and tmux-turn.sh, one plain command per step. The permission check can't read wait loops.

### The comments pass (open, next in the landing queue)

- **Brief, in the person's words:** "prepare the comments only pass over solution and tests as a patch: take out dates, section signs, \"the person\" and review history, keep what explains the code. proof: every file compiles to the same bytecode with docstrings stripped, before and after. it lands after the full set, because code is on hold"
- **Patch:** in the shared trials folder, comments/comments.patch, sha256 `5a1d06e40cab6fd5c4f0701b67c61e32bedb4526340308c1d831fa0d901944c1`. It was made on `6f7dbd6` and applies cleanly to `3e88fa7`. It covers 50 .py files under solution/ and tests/, comments and docstrings only.
- **Proof script:** comments/same_bytecode.py, next to the patch. Run it as `python3 same_bytecode.py <before-tree> <after-tree>`; it prints "N files compared" and lists any file that differs, exiting 1 if one does.
  - It strips docstrings in the AST, then compares instructions and constants with line numbers ignored. That includes a class's own `__firstlineno__`, which Python 3.13+ stores in the bytecode; on 3.14 it sits inside the instruction (`LOAD_SMALL_INT`).
  - Result on `6f7dbd6` against the patched tree: 51 files compared, all the same.
  - Controls: a comment and docstring edit passes, a class moved by comment lines passes, and a changed string is caught.
- **Done by:** four general-purpose agents, on disjoint files of one clone. One of them used forks of its own.
  - Comment lines with "the person", "review" or a date went from 263 to 10 (the dev-hook tests left out of the count), and no `§` is left in any comment.
  - The 10 left use "the person" for the plugin's user, `review` as `expiry.review()`, or point to reviewer.md.
- **Kept on purpose:** string literals (code); class and test names; "job 2" to "job 5" as feature names; model names where a test or class name needs them; the "Slice 1's build" DECISIONS pointer; scrub.py's gitleaks licence date.
- **Leave names** (the person's call): eight test names carry review history, such as `test_review2_bug1_…`, `test_round4_bug1_…` and `test_review_round_1_shapes`. They stay as they are.
- **What its landing review may still ask:**
  - a comment the agents reworded that now says something false or vague. Two rewordings were flagged and checked: shellwatch's "failed five reviews" is now "proved unreliable", and store.py's stale "until a later slice needs them" is now "expiry.py checks them at session start";
  - a leftover marker the review counts as process, not product, for example "the person" in a comment where it means the plugin's user, or a DECISIONS pointer written in words;
  - lines over 120 characters. Four remain, all there before: guards.py:48 and store.py:404, 442 and 496;
  - that the proof covers only .py files. Shell scripts under solution/ were not part of this pass.
  - If it finds anything, the brief allows a fix to comments only. Rerun same_bytecode.py, the base against the fixed tree, before resending.

### Spec fixes (landed)

- **Spec docs**, known edges as one list and boxes only for planned work: `03ba7ff`.
- **Spec fix 1**, three claims in the summary and known edges: round 1 landed as `52fa66c`.
- **Spec fix 2**, when the backstop tells back and asks for a guard: round 1 landed as `3e88fa7`.

### Other state

- Parked, the person's call: the plain line on screen and the guard case fix. Each gets one line in the README's Known limits (the README pass, `a2ae33a`, has landed), and no spec entry.
- Waiting, not to land unless the person says: spec boxes 1 and 2 (box-words/box-words.patch `f30bea43…`, box-forbids/box-forbids.patch `c3f91c95…`). Boxes 3 to 6 are not built ("stop at box 2").
- Landed today from this session's work: the guard forms `893e5bc`, and the reminder on every message `6f7dbd6` (round 3).
