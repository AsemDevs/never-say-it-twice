**Their words:**

(none since the last entry)

**What I did:**

- The fix-check stand-in confirmed every fix from round 1 against the code, except one new line I wrote in that round. The `.lock` row says the lock keeps two hooks from writing `state.json` at once. But `store.add`, which keeps a new rule, doesn't take the lock: only grants, allowed runs, retiring, moving an anchor and the stale-line list do. The row also contradicts the README's existing "No lock between sessions" limit.
- Its notes:
  - the lessons lock file is named `<session id>.lessons.json.lock`;
  - `nsit allow` also creates `.lock` in a project with no rules;
  - an anchor's own file is read whatever its type, so "text left only in a README counts as gone" holds only when the README isn't the anchor's file;
  - `vendor/`, `dist/`, `build/` and `target/` are not skipped by the anchor search.
- That is the unit's second failed round, so I stopped under the two-rounds rule, and asked the person to approve one more wording round. The patch is not proven or handed over.

**Files changed:** this entry only, in this checkout.

**Where it stands:** blocked: waiting for the person's call on one more wording round.
