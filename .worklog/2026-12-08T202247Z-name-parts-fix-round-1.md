**Their words:**

(none since the last entry; this follows the stand-in review's report)

**What I did:**

- The stand-in reviewer reported 1 bug (a secret leak) and 2 notes. The bug: each code shape only had to match the start of the value, so `auth:p@ssw0rd!`, `cookie: MySecret#2024`, `session::Zq8vLm3TxQab` and similar were kept where main dropped them. Note 1: names that end in the part (`REDIS_AUTH`) were covered too, though the `.env` reader treats them as secrets. Note 2: the tests lacked such values.
- Fix round 1, test first: I added the reviewer's rows and the `REDIS_AUTH` and `AUTH` cases, and saw 9 failures. Then I changed the code: each shape must now take the whole value, up to the end, a space or one of `(),;*`. Only a bare name (`auth`, `Session`), never all capitals, counts now.
- I updated DECISIONS §15 to say exactly that, with a third accepted cost pinned by a test: a call's unquoted, unnamed arguments after a `::` path are kept.
- In the clone, all 1205 unit tests pass and ruff is clean.
- Started a fresh stand-in to check only the fixes. It hasn't reported yet.

**Files changed:** this entry. In the trials clone: scrub.py, test_plugin_scrub.py, DECISIONS.md.

**Where it stands:** not finished. I'm waiting for the fix check; the patch goes to slice 3 once nothing is open.
