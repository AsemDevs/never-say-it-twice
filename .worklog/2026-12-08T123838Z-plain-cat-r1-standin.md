**Their words:**

(none since the last entry)

**What I did:**

- The finishing session sent plain-cat round 1 (sha 354d1bf2…, on `38f96bb`). It denies any `(` or `)` and pins 30 new must-stay-denied commands. Its own stand-in found nothing open.
- It names two kinds of command main denied that now pass:
  - redirects to /dev/null after a look;
  - a git look (`git diff --output=…`, `git grep -O…`) joined after a cat. Each of these also passes alone on main.
- Its person's call, as relayed: this is plain-cat's only fix round. If my review finds anything open, plain-cat is dropped.
- I cloned main, applied the patch (clean) and started a stand-in fix check there. I asked it to judge both kinds against the person's bar ("nothing main denies today may pass") and to check brace-only function forms. It is still running.

**Files changed:** none committed. Uncommitted: unseen-tags round 1.

**Where it stands:** waiting for the job 5 reviewer to end (then the unseen-tags recheck), and for the plain-cat round 1 stand-in.
