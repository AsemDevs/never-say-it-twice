**Their words:** none since the last entry.

**What I did:**
- The fix-check agent on README tidy r5 found the guards limit still overclaims.
  - The README's parentheses and the new DECISIONS bullet read as a full list of what is never told after a shell call.
  - Two more cases are never told:
    - a write through a symlinked folder under a wider guard (already in DECISIONS near "doesn't see writes through it");
    - a guarded tree with a folder that can't be read, where the whole check is skipped and only logged.
  - Its notes: the README's "listed in DECISIONS" names no section, and the new bullet sits under the pre-call check rather than the post-call one.
  - Everything else held, including the escape check against 44763fe.
- This is the third failed round on the same line, so I stopped and am reporting with a wording that lists no cases in the README.
- The requirements unit's fix check is still running.

**Files changed:** none except this entry.

**Where it stands:** README tidy blocked on the person's call; the requirements unit sits on top of it.
