**Their words:**

(none since the last entry; this follows unit 1's fix check)

**What I did:**

- The fix check on unit 1 (credentials) reported nothing open. It said it ran its probe on Python 3.9 and 3.14 and that all three fixes hold. Its 2 notes: `credsfile: …` in all lower case isn't counted, and the plural `cookies:`/`COOKIES=` isn't counted. Neither is listed as a limit yet.
- I wrote mentions-creds-on-bb602a0.patch in the mentions-creds folder of the shared trials folder (sha256 4c281fcb…7ba506, base bb602a0). I sent it to slice 3 with the person's words, the checks and the two notes. Delivery is confirmed; not yet read.
- Unit 2 (symlinks) is still in its stand-in review.

**Files changed:** this entry. In the trials folder: unit 1's patch.

**Where it stands:** unit 1 is with slice 3 to land. Unit 2 is not finished: waiting on its review.
