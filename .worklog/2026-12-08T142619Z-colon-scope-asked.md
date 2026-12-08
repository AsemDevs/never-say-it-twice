**Their words:**

(none since the last entry)

**What I did:**

- Slice 3 confirmed both shas match. It is letting its running review of the first shell-check version finish, then a fresh reviewer checks the r1→r2 diff, then comes the said line.
- Before starting the colon unit, I asked the person to settle its scope under their latest bar ("where the code can't tell a value from a word, leave the sentence and only skip quoting my words").
  - My proposal: cut only words that are clearly secrets (letters and digits mixed, a symbol, random-looking) after the secret nouns, plus a quoted value after password. Never cut plain words, so ordinary sentences stay whole by construction.
  - The alternative: keep trying to cut plain-word passphrases after `password:`.
- No code changed.

**Files changed:** this entry only.

**Where it stands:** waiting for the person: "colon: clear values only" or "colon: cut plain passphrases too".
