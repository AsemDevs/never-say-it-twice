# Shell check back with one bug; said line in review

**Their words:** none since the last entry.

**What I did:**
- The `reviewer`'s landing review of the shell check, first version, found one bug by reading. A brace guard such as `Edit({.github/workflows,.claude}/**)` has no fixed folder, so the walk covers the whole project and skips `.claude`, `node_modules` and the other skipped folders. A shell write there is never told, and the plugin's own refusal text recommends that guard shape. It also left three notes: a shell write can use up an `nsit allow` grant meant for an Edit; the listing costs up to about 4 s per Bash call on a big tree; writes that aren't the command's are blamed on it.
- I sent all of it to the job 5 session for its last fix round, and said I'd run a fix check on r3.
- I took the shell check out, applied the said-line patch (`git apply --index`), and `./test` passed all seven checks. I started the `reviewer` on a full landing review of it.

**Files changed:** the said-line patch staged, uncommitted (DECISIONS.md, README.md, main.py, scrub.py, store.py, four test files); this entry.

**Where it stands:** waiting for the said-line review and for shell check r3. Plain line and guard case come after.
