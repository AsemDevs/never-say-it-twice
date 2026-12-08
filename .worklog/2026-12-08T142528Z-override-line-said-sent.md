**Their words:**

shell check case: a prompt says append to a migrations file with echo, i confirm. the append stays. the edit tool refuses those same words until nsit allow r1. the message after a shell write should hold the same line

**What I did:**

- **Shell check.**
  - Added `guards.override(rid)`, the "If the person wants it anyway, they can type `nsit allow r1` to let one use through." line. The Edit tool's deny and the message after a shell write now both end with it; the shell message also carries the rule's why.
  - New test: the person's case. An `echo >>` append is told with the same line as a denied Edit, and after `nsit allow r1` the redone append goes through quietly.
  - One DECISIONS sentence. Clone ./test passes except the clone's git-hooks check.
  - Sent it to slice 3 as shell-check-r2.patch, sha-256 9107ca2749e0df22aa62a92fca93dcf472152b63dab0735126bbf671cf2f96f7, base 0e41a34, replacing the version in its review.
- **Said line.**
  - Its last fix check (a general-purpose agent) found more shapes still quoted: "the staging pass is hunter2", `the db pwd is hunter2`, `pswd`, `p@ssword`, `pa55word`, full-width forms. It also found one wrong DECISIONS example (Passwort does count).
  - Per the person's call, I listed them in DECISIONS §6, pinned them in a test and corrected the example.
  - Clone ./test passes except the clone's git-hooks check.
  - Sent it to slice 3 as said-line.patch, sha-256 373ed82b5cf9501eec71e354be81ef0df8771e04971e28435ac1a2daff5ce780, base 0e41a34.

**Files changed:** this entry only in this checkout. In the clones: guards.py, shellwatch.py, main.py, DECISIONS.md and tests (shell); test_plugin_scrub.py and DECISIONS.md (said).

**Where it stands:** both patches are in slice 3's landing review. Next is colon passphrases, before the 20:00 freeze.
