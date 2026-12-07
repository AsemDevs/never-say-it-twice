**Their words:**

> harden the scrubber as a patch, the way job 4 was built: clone main in your scratch folder, never write in this checkout, the session slice 3 lands it. these are still kept today: --token VALUE and --password VALUE on a command line, curl -u user:pass, a value shorter than 8 characters after a secret name, Authorization: Token VALUE, and a short Basic value. tests first, no eval runs.

**What I did:**

- Read the old handoff, the earlier patch work-log entries (scrubber hardening, job 4, job 2's modules) and the job 2 patch README, to follow the same way of working.
- Cloned main (`dc7cec2`) from GitHub into my scratch folder. A probe there confirmed all five cases are kept today.
- The advisor reviewed my plan. Its main points: start from the rows that must stay (existing pins, `TOKEN_TTL=86400`, flags in prose, `-u` outside curl, guard strings); drop curl's whole `user:password`, because a key can sit in the user slot; give the header its own pass that keeps the scheme word; add speed tests. I followed them.
- Wrote the tests first in the clone (a new `CommandLinesAndHeaders` class, new `KnownGaps` pins and two speed tests) and saw them fail: 49 failing cases.
- Changed `scrub.py`:
  - a short value goes only after a name that ends in its secret word;
  - a secret flag's value goes;
  - curl's login goes, on curl lines only;
  - an `Authorization:` credential goes and its scheme word stays;
  - a short Basic value goes when it decodes to `user:password`.
- One new speed input took 15 s: an unclosed quote after `curl -u`. I fixed the pattern so the user part stops at its first `:`. It now takes 0.04 s.
- Updated DECISIONS §15 and one README sentence in the clone.
- Slip: I ran `./setup` and `./test` once from this checkout instead of the clone. `./setup` set the hooks path to the value it already had. `./test` passed and wrote the "tested" stamp in this checkout's git folder, for the other session's tree as it stood then. I couldn't undo that, because I don't know what the stamp held before. After that I ran both in the clone by absolute path: all seven checks passed.
- Started one review stand-in (a general-purpose agent briefed with the reviewer's rules) on the clone. It is still running; I have no result yet.

**Files changed:** this entry only, in this checkout. Also the "tested" stamp in its git folder (the slip above). In my scratch clone: `solution/hooks/nsit/scrub.py`, `tests/test_plugin_scrub.py`, `DECISIONS.md`, `README.md`.

**Where it stands:** not finished. I'm waiting for the review stand-in. After that: fixes and one fix check, then the patch, its README and the fresh-clone proof in the trials folder, then the hand-over to the slice 3 session.
