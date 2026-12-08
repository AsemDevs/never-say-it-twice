# Unit 3 on scrubbed marks; unit 4 sent; unit 5 in review

**Their words:** "marks from scrubbed prompt"

**What I did:**
- Unit 3 (notes and marks):
  - a prompt that mentions a secret now gets `prompt_marks` from `scrub.scrub(prompt)`, and I removed my never-a-lesson fix;
  - the tests now show the person's two-command rule stays theirs with a secret in the prompt, that no digest is of a scrubbed token, and that an id named beside a secret still ends its guarded rule;
  - I updated DECISIONS and README, and recorded the bar fixture again (10 entries, the person's yes);
  - `./test` passes except the git-hooks check;
  - a fresh agent is checking only the round 1 fixes.
- Unit 4 (brace cap):
  - the fix check found nothing open;
  - I made its one note's one-line fix (main.py plain_file reads a new guard with the cap, for the right reason); `./test` passes;
  - I sent the patch to slice 3 (sha256 f4a5b2c8…; it applies on a776962). Slice 3 has asked the person for "land brace cap", and says its own-parts unit adds its own cap of 64 too, so the two should agree.
- Unit 5 (allow is not naming):
  - its fork built it on top of unit 2: the id right after "nsit allow" isn't counted, and any other mention still is;
  - with unit 2 and 5 together, the bar fixture is byte-identical to main's;
  - I started its review.
- Slice 3 reported:
  - the folder change landed as a776962 with CI green;
  - its batch review left three notes on the folder change;
  - it has asked the person for "land rule ids" and "land state rebuild".

**Files changed:** this entry. Outside the repo: the clones and patch files.

**Where it stands:**
- units 1, 2 and 4: with slice 3, waiting for the person's word there;
- unit 3: fix check running;
- unit 5: in review.
- Fix rounds: unit 3 round 1, unit 4 round 1.
