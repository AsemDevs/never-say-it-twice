**Their words:**

(none since the last entry; the fix check reported)

**What I did:**

- The fix-check agent I started checked round 3's change to 3 and the C undo, read-only. It said it changed nothing in the clone and ran its repros as scripts in my scratch folder; it also ran the plugin's test files, which passed. It reported:
  - the C undo: closed; the turn that raised a proposal may edit its line again;
  - 3: still open, with two bugs:
    - "Stop logging with print()" with a rule in positive words is still refused as a copy, because "stop" alone isn't a negation word;
    - worse: once either side negates, every line that shares a few words reads as a change, and the proposal goes to the first such line. With "Keep log messages short." above the print() line, the proposal names the unrelated line: a yes deletes it and leaves the print() line, and a no ends the rule;
  - one more, minor and older than this round: a moved-path proposal on the same line stops the raising turn's own edit of that line (a yes, `accept N` or `reject N` still work).
- I stopped: the wrong-line proposal can delete a line the person wrote, which breaks a job, and 3 has had its rounds. I didn't start the docs.

**Files changed:** none in this checkout except this entry.

**Where it stands:** blocked: waiting for the person's call on 3.
