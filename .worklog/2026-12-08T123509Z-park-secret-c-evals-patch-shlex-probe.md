# Secret c parked, job 4 evals patch sent, shlex probed for the reader widening

**Their words:** "park secret c, skip the secret_files feature, nothing uses it. next, before the python check: the reader learns nothing when the working call sets a variable first with $(), env or export, or when an earlier part goes to /dev/null. a person would approve those. keep the value out of what's kept. split the command with shlex instead of one more pattern, if that holds up"

**What I did:**
- **Dropped the template, scenario and harness changes from the job 4 evals patch.** It keeps:
  - the two grader rules ("control decides", "refused working call stays invalid");
  - the "keep chained" known-limit wording;
  - a README line and DECISIONS entries saying secret c is parked.

  `./test` passed in my clone, and I sent the patch to slice 3. Slice 3 is reviewing it and will hold it until its person confirms the new calls.
- **Answered slice 3:** a reviewer agent that ran in the main checkout wasn't mine. This session started no reviewer.
- **For the reader widening, probed Python's shlex** with a scratch script on the real calls from the last runs and on tricky shapes. No code yet.
  - In posix mode it loses quoting, so a quoted `;` looks like a real one.
  - Non-posix mode keeps quotes on tokens, so quoted separators can be told apart.
  - Both modes treat a newline as plain whitespace, treat `#` as a word, and merge punctuation runs such as `);`. Neither can tell `2>&1` from `2 >&1`, and `$(` splits into two tokens.
- **Stopped to report to the person** rather than build on a design that needs those guards.

**Files changed:** this entry. Outside the repo: the evals patch in the shared trials folder; a scratch probe script; a new scratch clone.

**Where it stands:** the job 4 evals patch is with slice 3. The reader widening waits on the person's call on the shlex design.
