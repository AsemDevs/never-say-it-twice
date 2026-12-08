**Their words:**

(none since the last entry)

**What I did:**

- The README fix check (a general-purpose agent) found nothing open, with one note: the `_NOT_THE_TAGS` pointer was too narrow. I fixed it in DECISIONS.
- Clone ./test passes except the clone's git-hooks check.
- Sent the README pass to slice 3 for landing: readme-pass.patch in the reminder-fix folder, sha-256 7d3e990647b77fa7ab3f74a196d9f9c71cf4c41cd6334ddacbafe2a5d2745705, base 3cfe8ce. It touches README.md and DECISIONS.md only.
- I told slice 3 the colon unit is parked and not for landing.

**Unit report:** README pass. Clone ./test passes except the clone's git-hooks check. `git commit` is slice 3's at landing. My review found five issues, all fixed, and the fix check found nothing open. Fix rounds: 1. Escapes: none counted this unit.

**Files changed:** this entry only in this checkout. In the readme clone: README.md and DECISIONS.md.

**Where it stands:** the README is in slice 3's landing review. After it lands come the final-set numbers and the video link, which need the person's go for the final run.
