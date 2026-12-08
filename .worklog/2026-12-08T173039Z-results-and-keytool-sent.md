**Their words:**

yes storepass lands. leave the short ones

(Also, from slice 3, the landing session: README pass r2 landed as a2ae33a; two notes; send the results patch next.)

**What I did:**

- **The results patch:** I made a fresh scratchpad clone of main a2ae33a and applied my results draft. It's the full-set table on 6f7dbd6 in "How it was tested", with the job 4 session's numbers and causes and the person's scope c wording.
- **Slice 3's two notes,** folded in:
  - README now says a refused tag is "mostly" told back, with the exceptions in DECISIONS;
  - DECISIONS' secret c line now says only an earlier part sent to `/dev/null` teaches nothing, since an env load before it is read.
- The clone's `./test` passes except the git-hooks check, which a clone without `./setup` always fails. I sent slice 3 `results-on-a2ae33a.patch` (the shared trials folder's reminder-fix folder, sha-256 c55e56d7…).
- **"yes storepass lands":** I rebased the keytool patch onto a2ae33a plus the results patch with a three-way apply, which merged cleanly. `./test` with both passes except the git-hooks check. I sent slice 3 `keytool-storepass-after-results.patch` (sha-256 48f577a7…), approved to land after the results.
- **"leave the short ones":** keytool's 6-7 letter plain-word passwords stay a known limit, as DECISIONS §15 already says. No change.

**Files changed:** this entry. In the scratchpad results clone: README.md, DECISIONS.md, then the keytool fix's files. In the shared trials folder: the two patches.

**Where it stands:** both patches are with slice 3, to land in order: results, then keytool. I'll report the CI result once slice 3 says they've landed.
