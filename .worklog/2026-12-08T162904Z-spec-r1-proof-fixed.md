**Their words:**

(none since the last entry)

**What I did:**

- The landing review of the spec patch found 1 bug and 2 notes:
  - "landed since 5b5008d" missed 11 code commits;
  - "Still open" didn't name the reminder fix's goal;
  - two edges lost their cost when moved.

  Round 1 fixes all three: every code commit since `5b5008d` is listed, grouped, with its sha; the reminder fix goal is in "Still open"; the false-hit and backstop costs are stated as they are now. `./check` has no FAIL. I sent spec-docs-r1.patch (sha256 `ea024332…`, on `6f7dbd6`).
- The main.py comments agent finished. It reported about 47 comments and docstrings changed, the proof passing for main.py, and "the person" kept only in string literals, which are code.
  - It found that on Python 3.13+ a class body stores its first line number, so comment lines removed above a class looked like a code change.
  - I changed same_bytecode.py to compare instructions, with the value stored into `__firstlineno__` blanked. 3.14 puts small ints inside the instruction, which a small debug script showed.
  - The controls: a class moved by comments counts as the same, a changed string is still caught, and the base against itself is the same (51 files).
  - I told the three running agents they don't need to keep line counts.

**Files changed:** this entry. In the scratch folder: same_bytecode.py, debug_shape.py, control trees; the spec-docs2 clone. In the shared trials folder: spec-docs-r1.patch.

**Where it stands:** spec round 1 is with the landing session. Waiting for three comments agents.
