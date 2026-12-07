## Their words

(no new message since my last entry; the round 2 fix check's report arrived)

## What I did

- The round 2 fix-check `reviewer` found, by reading, one bug still open. The settings-group names now give the intended answers, and the round 1 cases hold.
  - The bug: a `.env` value that holds a secret word anywhere (`Strawberry cookie jar`, `secret_Xk9…$Tail9876`) counts as "name-like", so it waits for the last pass. An earlier pass then cuts it short, and the rest of it is kept. That is the round 1 fix check's leak (a) again.
- It also listed 4 nits, recorded here, not fixed:
  - a `.env` value equal to half a secret name (`access`, `OPENSSH`) is still dropped first;
  - `scrub_anchor` cuts a value before the first pass;
  - a password inside a `DATABASE_URL` isn't registered, while setting-like values under strong names are dropped from guards;
  - the name `name_like` says less than the test does.
- This is the second failed round on the same problem, the `.env` pass. Under the repo's rule I stopped: no third fix, no commit. I reported to the person with the options.

## Files changed

none (this entry only)

## Where it stands

Blocked: waiting for the person to choose how the `.env` part goes on. Nothing is committed; the tree still holds the patch and both fix rounds.
