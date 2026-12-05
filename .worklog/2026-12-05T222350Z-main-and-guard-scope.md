**Their words:**

> we commit straight to main in this repo, the history stays linear. fast-forward decisions into main delete the branch and commit to main from now on ne change in 12: only ask for a guard when the rule names a command or a path. something like use retryFetch instead of fetch can't be caught by a pattern so it stays a reminder.

**What I did:**

- I fast-forwarded the `decisions` branch into main and deleted the branch, so history stays linear. From now on I commit straight to main.
- I changed DECISIONS.md §12 so a guard is asked for only when a rule names a command or a path. A rule like "use retryFetch instead of fetch" stays a reminder and is never counted or blocked.
- I spelled out how the script spots a command: backticked text whose first word is a program on PATH or a project script, so `npm test` counts and `retryFetch` doesn't.
- I updated the §5 reminder wording to match, and split the §4 tag example so the retryFetch rule has no guard and a separate `npm test` rule shows one.
- I committed this change and this entry to main.

**Files changed:** DECISIONS.md

**Where it stands:** Done and committed on main. Waiting for them to say when to start building.
