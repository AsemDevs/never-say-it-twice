## Their words

yes finishing name parts. and from now on keep reviews lean: the reviewer reads only the plugin code and tests the unit changed, not docs, spec or the work log. one review and one fix check per unit. anything still open after that goes on the finishing list, unless it leaks a secret or breaks a job.

## What I did

- Confirmed `./check` exits 0 with WARNs. Ran `check.yml` by hand on the pushed `main` (run 47831832311); it succeeded.
- `.github/workflows/check.yml` now runs on pushes to `main` and on pull requests, as well as by hand. I updated its comment, and the matching comment in `ci.yml`.
- DECISIONS:
  - the `check.yml` triggers are marked done;
  - the person's lean-review rule is recorded, with my details: the brief names only the changed plugin files; leftovers after the fix check go to Finishing and count as not open; a unit with no plugin changes still gets a reviewer, told that;
  - the name-parts call is recorded.
- Spec:
  - the hardening section is cut to one line with the full sha;
  - the order table has the `check.yml` row;
  - each job's checklist (jobs 2 to 5) ends with updating its part of the README;
  - "Every unit" states the lean reviews;
  - Finishing has the name-parts item.
- `./test` passes. Started a `reviewer`, told that this unit changes nothing under `solution/` or `tests/`. It is still running.

## Files changed

.github/workflows/check.yml, .github/workflows/ci.yml, DECISIONS.md, notes/spec.md

## Where it stands

Not finished: waiting for the reviewer, then commit, push and CI (now both `ci` and `check`). Then job 3.
