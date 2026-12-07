**Their words:**

(none since the last entry)

**What I did:**

- The results reviewer's real report said nothing open, with three nits:
  - c's new fail sits under its old pass with no note that the old run had no secrets gate;
  - a wrong "§15" pointer;
  - 6 Dec in the rows against 7 Dec in DECISIONS.

  Its verdict stamped the tree. I committed `732014c` and pushed it (the person: "yes push"). CI (`ci`) passed on the full sha.
- I built the scrubber unit:
  - a bare-token pass in `scrub.py`: a run of 24+ token characters standing alone is dropped when `_looks_random` says so, or when it holds digits in 3+ separate runs;
  - tests: bare tokens in five sentence shapes; a measured, pinned miss rate (1 in 500 at 32 characters, 18 in 500 at 24); new false-positive cases; a git sha in prose pinned as a known over-redaction; speed cases; a `bare_token` fake added to the shared fakes, so the store and hook secrets tests send it through.
- Along the way I fixed two problems my first version had: a closing `.` blocked the match, and 11 in 500 32-character tokens got through.
- DECISIONS:
  - the §15 addition (mine);
  - the secrets-gate gap marked as closed;
  - the §2 line ("yes section 2");
  - the e run with Bash allowed recorded as dropped, with the person's reason;
  - the "§15" nit fixed while editing that line.
- `./test` passed. I started a fresh reviewer, and I'm ending my turn to wait for its real notification.

**Files changed:** `solution/hooks/nsit/scrub.py`, `tests/test_plugin_scrub.py`, `tests/plugin_support.py`, `DECISIONS.md` (staged).

**Where it stands:** waiting for the scrubber reviewer. Then: commit, then push (asking first). The person approved the scrubber direction but not this push. Then c's rerun, which is an eval run, so I ask first.
