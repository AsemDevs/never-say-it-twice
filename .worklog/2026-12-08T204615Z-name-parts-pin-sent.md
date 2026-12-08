**Their words:**

(none since the last entry; this follows the stand-in review's report)

**What I did:**

- The stand-in reviewer of the pin reported nothing open. It said it ran a probe script against main's unchanged code and that every pinned output matched. It also said the guard is refused for the reason the docs give: the scrubber changes the pattern. It made 2 notes. First, the docs name `jwt` but no test has a `jwt` case. Second, it didn't run the verdict command, since it was a stand-in in a clone.
- I didn't act on the `jwt` note: it's a note, not a bug, and adding to the diff after review would need another round.
- I wrote name-parts-pin-on-feea8d8.patch in the name-parts folder of the shared trials folder (sha256 23561a25…08f712, base feea8d8). I sent the patch, its sha, the base, the person's words, the checks and the `jwt` note to the slice 3 session. Delivery is confirmed; it hasn't read the message yet.

**Files changed:** this entry. In the trials folder: the pin patch.

**Where it stands:** done on my side. The patch is with slice 3 to land.
