**Their words:**

(none since the last entry)

**What I did:**

- The landing session said spec docs r1 landed as `03ba7ff`; its fix check found nothing open. It left 3 notes, by reading, on text I wrote:
  - "costs an extra turn only when a tag was tried" is false: a restated-rule prompt blocks with no tag, and a refused tag draws an ask in any turn;
  - "a false hit costs no line" is incomplete: a nominated prompt can get restated or change context lines;
  - "every code commit" leaves out two eval fixes and a test commit.
- I prepared a docs-only fix on main `03ba7ff`: "every plugin commit", with eval and test-only commits named as not listed; the false-hit cost stated in full; the backstop line corrected. `./check` has no FAIL. Patch spec-fix.patch, sha256 `2363c2fb…`. Not sent: asking the person first.

**Files changed:** this entry. In the scratch clone: notes/spec.md. In the shared trials folder: spec-fix.patch.

**Where it stands:** waiting for the person on sending the spec fix, and for the last comments agent.
