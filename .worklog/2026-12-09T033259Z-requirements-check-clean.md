**Their words:** none since the last entry.

**What I did:**
- The requirements fix-check agent found no bug or bypass.
  - Every changelog quote is exact and under its heading.
  - Nothing the README promises needs a version after 2.1.288.
  - The without-git stale-line clause is true to handwritten.py, and README and DECISIONS agree.
- Its one note: the `prompt_id` hook input field, without which Stop keeps nothing, isn't dated by the changelog, and was only seen working on 2.1.337. I added a line saying so to the DECISIONS versions entry in the requirements clone, as the note asked. That line gets checked with the tidy's next round.

**Files changed:** none here except this entry; DECISIONS.md in the requirements clone.

**Where it stands:** the requirements unit has nothing open but sits on top of the README tidy, which waits on the person's guards line call.
