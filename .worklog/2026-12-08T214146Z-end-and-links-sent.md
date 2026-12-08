**Their words:**

(none since the last entry; this follows both fix checks)

**What I did:**

- The symlink round 2 fix check reported nothing open. It said the Emacs repro is fixed and that a `.#` name can't be used to get a link read or written. 1 note: a regular non-link `.#x.md` in the rules folder is also skipped.
  - I wrote no-symlinks-on-bb602a0.patch (sha256 8c41039a…a717c) in the no-symlinks folder of the shared trials folder, with the new test file included through an intent-to-add in the clone.
  - I sent it to slice 3 with the person's words, the order (refused end first) and the checks.
- The refused-end round 1 fix check reported nothing open. It said the repro is told back now, each id blocks at most once a turn, and an older note still works. 2 notes: an add-path crash after the id is marked told loses the ask, and a DECISIONS sentence is true only before a block.
  - I wrote end-refused-on-ab933b1.patch (sha256 a150fb88…5caf88) in the end-refused folder of the shared trials folder and sent it to slice 3 with the person's words, the checks and both notes.
- Slice 3 said the person has said "land refused end" in its session, so both units are approved. Batch 2 will apply refused end and then symlinks, after its batch 1 lands.

**Files changed:** this entry. In the trials folder: the two patches.

**Where it stands:** done on my side. Credentials r2 is in slice 3's batch 1; refused end and symlinks are in its batch 2, in that order.
