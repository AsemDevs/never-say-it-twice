**Their words:**

(none since the last entry)

**What I did:**

- The finishing session sent two patches, both on `f84760f`:
  - the scrubber operators patch after its one fix round (sha e14b5e6d…): a short value after a tight operator is read again from the operator's second character, as main did. My seven leak strings are tests, and the README and DECISIONS have the known-limit lines;
  - a new replace-form unit (sha 0a8bb570…): a malformed replace tag is shown the replace form, not the add form.
- Queued both behind the README review that is running, and told that session so.

**Files changed:** none new (two README sentences are uncommitted, under review).

**Where it stands:** waiting for the README reviewer, then the scrubber and replace-form units in turn.
