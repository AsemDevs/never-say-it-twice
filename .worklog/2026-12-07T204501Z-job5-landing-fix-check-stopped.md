**Their words:**

(none since the last entry; the fix check reported. Slice 3's session also said main moved to `3cdb8ba` with the source-name unit, that branch-merged lands next, and that its own two doc lines stay out of my patch.)

**What I did:**

- The fix-check agent I started checked the four landing fixes, read-only. It said it changed nothing in the clone, ran its repros as scripts in my scratch folder, and ran four of the plugin's test files, which passed. It reported:
  - **3** (the scrubbed path) and **4** (the word scan): closed. For 4 it added a size note: the prompt's words are worked out again for every kept rule, so a pasted log of about 1.5 MB with 60 rules could pass the 10 s hook limit.
  - **1** (replace): closed for `replace`, and the id check doesn't match r1 inside r10. It found a related open bypass: `reject N` retires every rule a proposal holds, so a guarded rule that joined another rule's proposal ends, guard and all, though its id was never shown or typed.
  - **2** (the pointer): open, and my fix introduced damage. It removes the first " · replaces: … line N" it finds on the why line. When the why text or the person's quote holds those words, it cuts the wrong part, and in one case it deleted the whole `said:` source.
- I stopped, as the person asked: 2 needs a second round, and 1's reject path is a new bypass of the same kind.
- I changed nothing after the fix check and didn't rebuild on the new main.

**Files changed:** none in this checkout except this entry.

**Where it stands:** blocked: waiting for the person's call on a second round for 2 and on 1's reject path.
