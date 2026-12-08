# One-file ask: fix round 1, fix check running; secret c known limit sent

**Their words:**
- "change: the single file ask goes to slice 3 as soon as it passes review, no hold. next, before any code, tell me in a few lines how you would make secret c pass without widening the shell reader that failed two reviews, or say plainly that you see no way"
- "yes 3 sonnet runs of expiry e and expiry a with the single file ask on top of the reminder unit, before it goes to slice 3. have its review check the two asks cannot fire on each other's answer. secret c: do not build the stop ask, write its cause in the known limits"

**What I did:**
- **The one-file ask's review agent found 2 bugs:**
  - the ask fired when the person named the file as `@path`, `path:12`, `./path` or `path\x`, or in the middle of a long prompt;
  - an anchor in a secret file showed text the store drops.
  - Its 3 notes: a too-loose test, a refused answer only logged, and a folder taken for a file.
- **Fix round 1, tests first** (12 new cases failed, then passed):
  - path-form digests in the prompt note, and no ask for a cut prompt or an old note;
  - the `scrub_anchor` check;
  - a file on disk only, and no leading `./`;
  - the wide-scope test is tight again.
  - The clone's `./test` passed.
- **Recut the patch** on top of the scope b patch (sha256 0dc4dc49…4524).
- **Started a fresh general agent** to check the fixes, including the person's point that the two asks can't fire on each other's answer.
- **Asked slice 3 again for the reminder unit:** it isn't on main, and slice 3 said earlier it hadn't arrived. The expiry runs wait for it.
- **Secret c:**
  - wrote its cause in the README's Known limits and as DECISIONS job 4 call 17, in a docs clone;
  - sent the patch to slice 3 (sha256 6d9d9bba…082b).
- **By mistake, I ran the repo's `check` script in the main checkout** while trying to read its usage. Only its first line was shown, and I changed no files with it.

**Files changed:** this entry. Outside the repo: the scratch clones and patch files.

**Where it stands:**
- The one-file ask waits for its fix check, then for the reminder unit and the expiry runs.
- The secret c docs patch is with slice 3.
