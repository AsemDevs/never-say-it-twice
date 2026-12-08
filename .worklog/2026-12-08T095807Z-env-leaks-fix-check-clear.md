**Their words:**

(none since the last entry)

**What I did:**

- The fix-check stand-in found nothing open.
  - Each round-1 finding is closed, and both new patterns are linear.
  - Nothing main dropped is kept.
  - The walk is safe: symlinks aren't followed, pipes aren't opened, and log lines hold no values.
- Its three notes are cases main also missed. I recorded them as known gaps in DECISIONS §15:
  - a URL password with an unencoded `/`, `?` or `#`;
  - a very wide early folder using up the folder cap;
  - prefixed query keys, a leading `Password=` and all-digit passwords.

  It also noticed that `-ppass` loses its flag letter, which keeps no secret.
- `./test` passes in the clone.

**Files changed:** this entry only, in this checkout. In the scratch clone: `DECISIONS.md`.

**Where it stands:** waiting on the person's call on everyday URL passwords. Then proof on fresh main and the hand-over.
