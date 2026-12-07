**Their words:**

(none since the last entry)

**What I did:**

- The finishing session sent the README patch for jobs 2 to 5, built on `f2a0269`. It touches:
  - README sections, rows and known limits for jobs 2 to 4;
  - the plugin description in both manifests;
  - one DECISIONS §9 known-limit line, which nobody has reviewed;
  - spec checkboxes.
- I checked the hash and applied it with `--3way` (clean). `./test` passed and `./check` has no FAIL.
- I started one reviewer to check every user-facing claim against the code, and the §9 line. It is still running.

**Files changed:** uncommitted: `README.md`, `DECISIONS.md`, `notes/spec.md`, `.claude-plugin/marketplace.json`, `solution/.claude-plugin/plugin.json`.

**Where it stands:** waiting for the reviewer.
