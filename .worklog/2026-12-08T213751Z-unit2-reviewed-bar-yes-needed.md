# Unit 2 (rule ids) reviewed, nothing open; waiting on the bar yes

**Their words:** none since the last entry. Unit 2's fork and its reviewer reported.

**What I did:**
- Unit 2's fork built it in its clone on ab933b1:
  - an id counts only as lower-case `rN` on its own, in backticks, or after "rule"/"rules";
  - the digests go in a new note field `ids`;
  - four new tests, which failed before the fix;
  - one existing test changed from "R1" to "r1".
  - `./test` passes except the git-hooks check and the rules-view bar test, whose fixture changes for 4 entries (prompts naming an id gain `ids` in their note).
- The review agent (a general agent with the reviewer rules) found nothing open. By probe, it confirmed that stdout and the rest of the note match main's for every bar prompt, that old notes without `ids` never unlock, and that the new tests fail on main. Three notes:
  - a capitalised "R1 can go" fails without a word;
  - "Rules R1 and R2" counts only R1;
  - `nsit allow r2` still counts as naming r2 for end and replace, as on main.
- For the first note, I added "in lower case, as the plugin shows it" to the README line on ids, in the clone.
- Units 1, 3 and 4 are still finishing their test runs.

**Files changed:** this entry. Outside the repo: unit 2's clone (README).

**Where it stands:** unit 2 waits for the person's yes to record the bar fixture again; then its patch goes to slice 3. The others are still being built.
