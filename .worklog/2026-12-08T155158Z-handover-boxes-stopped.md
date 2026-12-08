**Their words:**

known limits stay five or six lines a person using it would meet. a parked unit gets a line only if a user would meet it. the rest stay out of the readme

stop the spec boxes after the check you are running, no more boxes, because they cannot land now and you are at 73 percent. write your hand over entry, then wait for the readme pass. add the cut of code after auth and session names to the known limits, a user will meet it

**What I did:**

- **Box 2.** Its fix check found a bug still open (a closed `-d 'x'` then a prose apostrophe still joins lines) and a bypass (`curl -sd '{…` keeps the login). I parked it.
- **Box 3** was built on main 2dda8ef, tests first, and clone ./test passes except the clone's git-hooks check. The person's stop came before its review, so it is saved unreviewed and not for landing. Its fixes:
  - a backtick continues a line only after a space;
  - single-dash `-storepass`-style flags drop their values;
  - a lesson guard is never built from a scrubbed command;
  - the gitleaks bound is 0.05 s;
  - DECISIONS line 472 is corrected;
  - the refused-scope note was already done on main.
- **The person's README calls:** Known limits stay five or six lines a user would meet, and a parked unit gets a line only if a user would meet it. I added the cut of code after auth and session names to the scrubber bullet in the README clone, which keeps six bullets.

**Hand-over for a fresh session:**

- **Main** on origin is 2dda8ef. The local main checkout belongs to slice 3, the landing session ("slice 3: spec gaps and job 3", socket 51196 in the cc-socks folder under the system tmp folder).
- **Landed today from this session:** the shell check (1cfee9c) and the said line (3cfe8ce).
- **Patches**, all in the shared trials folder's reminder-fix folder. Nothing else of mine is queued.

  | Patch | sha-256 | Base | State |
  |---|---|---|---|
  | `readme-pass.patch` | e28b5ee8b3fcdac20f18e374a19de2192676174099f72d225f77a9b2ad9e8ebd | 3cfe8ce | waiting: lands during the final set, after slice 3's queue; needs one rebase onto final main |
  | `clear-values-PARKED.patch` | 7407b57cba013647a59b17037369e83bb8f976524f5ce70a7a71ed82a3149623 | 0e41a34 | parked (colon/plain passwords; ~130 of 466 ordinary lines cut) |
  | `box1-name-parts-PARKED.patch` | 2d94ce1642e4bd4e5898b4a1b58642c37b8ddc03edacfb582608181868aa301b | 3cfe8ce | parked (still quadratic; a later cookie pair kept) |
  | `box2-command-lines-PARKED.patch` | 7f1439d8876a2dc4ace4767dd5304552f012d54b49c269042f1ab2d741ac11c1 | 3cfe8ce with box 1 staged (unstaged diff only) | parked (apostrophe join; `curl -sd` body) |
  | `box3-scrubber-notes-UNREVIEWED.patch` | 404f5da4618152cf539c55fcfb61f24109ec587699e17be21641b6aab0247f65 | 2dda8ef | built, never reviewed, not for landing |

- **The README pass at its rebase onto final main:**
  - the base is a scratchpad clone named `readme` (temporary); the patch above is the copy that lasts;
  - check every line against final main;
  - fold in the job 4 session's secret-c content (`/Users/Shared/nsit-trials/envload/secret-c-limit.diff`, sha-256 6d9d9bba33ed7c4da8af33ac58b5eb72f039d3c34e3bd609099912811b44082b): its DECISIONS call 17 goes in DECISIONS, but its long README sentence doesn't fit the six-line bar. The "few call shapes" bullet is in DECISIONS now, so put secret c's cause there, and in the README only if a user would meet it;
  - judge the parked units slice 3 named against "a user would meet it": the plain on-screen line (the README's tag bullet already says the tag is the only trace), the guard case fix (`)` then a word in a path; rare), the job 4 reader, clear values (the scrubber bullet covers it), and secret c;
  - keep the test numbers and video link "to come" until the final run.
- **The person's standing calls today, in their words:**
  - "review your units in your own clone with a general agent on the reviewer rules. don't start the reviewer agent in the main checkout, slice 3's landing review is the real one";
  - "known limits stay five or six lines a person using it would meet. a parked unit gets a line only if a user would meet it. the rest stay out of the readme";
  - "add the cut of code after auth and session names to the known limits, a user will meet it";
  - "leave it, and leave the said line words as they are" (main's `name: value` pass, and the said line's word list);
  - "yes skip test while landing" (from earlier, still standing).
- **Next step:** wait for slice 3 to say main is final, then rebase the README once, check it, and send it.

**Files changed:** this entry only in this checkout. In the readme clone: README.md (the auth/session code-cut limit).

**Where it stands:** the spec boxes are stopped by the person's call. Waiting for slice 3's word that main is final, for the README rebase.
