**Their words:**

next unit, from the spec's open list, a failing test first: the secret name parts auth, session and jwt reach code, so auth::verify_token, session: AsyncSession and Auth::attempt lose text, and a guard like Bash(npm run auth:generate-keys*) loses its tail and never matches. pin or narrow it. patch and sha to slice 3

**What I did:**

- Cloned main 3751c87 into a name-parts folder in the shared trials folder.
- Wrote the failing tests first, in a new `GroupPartNames` class in the scrubber tests. The four code lines and the guard failed on main's code: 6 failures, run shown.
- Narrowed the scrubber (`_code_after` in scrub.py): after a name that says secret only through `auth`, `session`, `sid`, `cookie`, `jwt`, `bearer` or `otp`, three code shapes keep their text: a `::` path, two or more capitalised words after `: `, and a lowercase command name after a tight `:`. Values with a digit, a quote or a `.`, values after `=`, and names that also hold another secret word still go, and tests pin that. A test also pins the accepted cost (`auth:correct-horse-battery` is kept).
- Recorded it in DECISIONS §15 and its Finishing line, and ticked the spec box.
- In the clone, all 1204 unit tests pass and ruff format and check are clean. I couldn't run the clone's own ./test: turning on its git hooks there was refused by the permission check, so I ran its steps one by one.
- Started a general-purpose stand-in reviewer on the clone. It hasn't reported yet.
- Slice 3 said the second-reader patch matches its sha and applies cleanly. It waits for the person's "land second reader".

**Files changed:** this entry. In the trials clone: solution/hooks/nsit/scrub.py, tests/test_plugin_scrub.py, DECISIONS.md, notes/spec.md.

**Where it stands:** not finished. I'm waiting for the stand-in review; the patch goes to slice 3 once the review has nothing open.
