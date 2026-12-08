**Their words:**

pin name parts

**What I did:**

- Reset the name-parts clone, dropping the stopped narrowing, which stays saved as its patch. Then I fast-forwarded the clone to main feea8d8, which now holds the memory notes and the second-reader record.
- Pinned main's behaviour in tests: `auth::verify_token(t)`, `Auth::attempt(…)` and `session: AsyncSession` lose the text after the name, and `Bash(npm run auth:generate-keys*)` loses its tail, so `guards.clean` refuses it. No plugin code changed. The pins pass on main, as a pin should; there is no failing test, since the call was to pin, not narrow.
- Recorded it in DECISIONS: a §15 bullet with the person's call and why the narrowing stopped, a line in "Known limits kept here, not in the README", and a note on the Finishing line. I ticked the spec box.
- In the clone, all 1203 unit tests pass and ruff is clean.
- Started a fresh stand-in reviewer on the clone. It hasn't reported yet.

**Files changed:** this entry. In the trials clone: tests/test_plugin_scrub.py, DECISIONS.md, notes/spec.md.

**Where it stands:** not finished. I'm waiting for the stand-in review; the patch and its sha go to slice 3 once nothing is open.
