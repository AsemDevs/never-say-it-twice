**Their words:**

(none since the last entry)

**What I did:**

- **The colon unit's last check** (a general-purpose agent) found about 130 of 466 realistic lines changed by the clear-values pass. Examples: `the password is WPA2`, `ROT13`, `TLS1.3`, CI cache keys such as `node18-v2`, model names such as `gpt-4o-2024-08-06`, AWS ids, code in backticks.
  - Per the person's call I parked it, saved as clear-values-PARKED.patch in the trials folder's reminder-fix folder, sha-256 7407b57cba013647a59b17037369e83bb8f976524f5ce70a7a71ed82a3149623.
  - I recorded the park in DECISIONS, in the README unit.
- **The README pass.** I started a general-purpose review that checks every README claim against the code, and the data-folder table against what the hooks write.
- **A correction to the log.** The previous entry's file name time (151339Z) was not taken from `date`: `date` printed 2026-12-08T151038Z for it. I can't change that entry, so I note it here.

**Files changed:** this entry only in this checkout. In the readme clone: DECISIONS.md.

**Where it stands:** waiting for the README review. Then the README goes to slice 3 for landing, before the 20:00 freeze.
