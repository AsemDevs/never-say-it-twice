**Their words:**

(none since the last entry; a message came from the slice 3 session, not the person)

**What I did:**

- Slice 3 said its person confirmed "land shell block". The patch is applied on its main (`70165b5`), and its landing review is running.
- I started the widened tag unit in a fresh clone of main `70165b5`.
  - The parked patch had been built on the no-add patch, which never landed. I applied no-add first (clean), then the parked patch.
  - One conflict, in `main.py` `on_stop`: two additions to the same line, which I combined.
  - I checked that it sits with slice 3's new rule ("ask again only when a tag was tried and not kept"). The non-nominated path already tells a refused tag back with its reason.
- I ran the new tests against main's own code: 31 failures and 1 error, so they still fail before the change. With the change, all 768 plugin tests pass.
- I added the DECISIONS entry "No nsit tag is unseen", and widened the no-add bullet to `rule` and `<nsit-add>`.
- I fixed one lint rule and two formatting lines. `./test` in the clone passes all 7 checks.
- I started a reviewer stand-in in the background. It has not reported yet.

**Files changed:** this entry only, in this checkout. In the scratch clone: `solution/hooks/nsit/tags.py`, `solution/hooks/nsit/main.py`, `tests/test_plugin_tags.py`, `tests/test_plugin_hooks.py`, `DECISIONS.md`.

**Where it stands:** shell block is landing on slice 3's side. The tag unit is waiting for its review.
