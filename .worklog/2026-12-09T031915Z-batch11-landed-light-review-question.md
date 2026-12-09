**Their words:** from now on: a patch its builder already had reviewed clean lands with a hash check, a clean apply, ./test and ./check, no second full review unless it changed to apply. docs only patches need no reviewer. land job 4's next turn fix before the readme tidy

**What I did:** The batch 11 reviewer found nothing open in the DECISIONS case line, with two notes. First, `_names` lower-cases a negated bracket glob as well, so `.[!A-Z]laude` isn't refused on any disk. Second, shellwrite's docstring still says its paths match "as the file tools' paths are". I committed it as a459ba5 (pre-commit `./test` passed) and pushed; CI is running. Then I checked the person's new rule against the commit gate. `.githooks/pre-commit` refuses any commit whose tree the `reviewer` agent hasn't stamped (`fingerprint.py --check-reviewed`), and CLAUDE.md forbids me running the verdict command. So "no reviewer" can't be followed as it stands. I'm asking the person: a light reviewer run that only checks hash, clean apply, ./test and ./check before stamping, or a change to the hook. Nothing is staged.

**Files changed:** DECISIONS.md and .worklog entries (in a459ba5).

**Where it stands:** waiting for the person's call on how to meet the commit gate under their new rule; batch 11's CI running.
