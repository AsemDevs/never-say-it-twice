# Kept list command in landing review

**Their words:** none since the last entry.

**What I did:**
- Shell comments feaf933: CI `ci` and `check` both succeeded.
- The "kept list" session sent rules-view (sha256 4c1339c2…, matches), on 3f83db8, quoting its person's word to send it. It adds `/nsit-rules`, a typed-only skill that shows kept rules as a read-only table, plus a prompt-hook branch for it, a 470-entry byte-for-byte bar against main's hook, and docs. Its rebase had two conflicts.
- I applied it on feaf933 (`git apply --index`), `./test` passed, and I started the `reviewer` on a full landing review.

**Files changed:** the rules-view patch staged, uncommitted (10 files); this entry.

**Where it stands:** waiting for the kept list review. Then the memory notes, last.
