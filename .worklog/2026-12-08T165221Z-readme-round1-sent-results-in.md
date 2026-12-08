**Their words:**

none (messages came from slice 3, the landing session, and from the job 4 session, not from the person)

**What I did:**

- **Slice 3's landing review of the README pass** found 2 false claims and 3 notes, on main 03ba7ff. I made a fresh scratchpad clone of 03ba7ff, applied the sent patch and did round 1:
  - DECISIONS' "launcher's edges" no longer says the plugin still works with a hanging start-up file. All six jobs are off with no sign.
  - I rewrote the README's job 4 call shapes from `lessons.read_call` and `_read_one`, and the DECISIONS call-shapes line points there.
  - Extensions names the test for each feature, and says these aren't the brief's four ideas. I dropped the quoted check-guard sentence, since no test asserts it.
  - DECISIONS line 3 now says the brief's four ideas aren't built.
  - I moved two notes/spec.md pointer lines to DECISIONS.
- **Checks:** `./test` in the clone passes except the git-hooks check, which a clone without `./setup` always fails. `git apply --check` passes on a fresh clone.
- **Sent to slice 3:** `readme-pass-r1-on-03ba7ff.patch` in the shared trials folder's reminder-fix folder, sha-256 02781a32… I also flagged spec.md line 15, which still promises Known limits lines for two parked units, and said the full-set results come as a separate patch.
- **The job 4 session** sent the full-set results on 6f7dbd6, at the person's call, for the README. A scope c follow-up on 6e73aa8 is still running. I replied that the results go in after this round lands, and asked which step of the lesson reader dropped job 4 a and b's failing call, since my reading of the code says that shape should read.
- The `-storepass` fix check is still running, and I don't know its result.

**Files changed:** this entry. In the scratchpad clone readme-r1: README.md, DECISIONS.md, notes/spec.md.

**Where it stands:** waiting on three things: slice 3's check of round 1, the `-storepass` fix check, and the job 4 session's scope c count.
