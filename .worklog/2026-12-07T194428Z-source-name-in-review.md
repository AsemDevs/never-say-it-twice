**Their words:**

no to both, keep it dropping more rather than less. next unit: a rule's source line names the person who said it, from the project's git user name, not "you"

**What I did:**

- Sent the person's "no to both" to the slice 3 session, word for word, to record in DECISIONS §15 when it lands the `.env` patch. Neither call changes the patch: both values already drop.
- The slice 3 session wrote earlier that its person set a new order: check what's built against the brief, then job 5, then the `.env` values. It will ask whether to land the `.env` patch now or after job 5.
- Started the source-name unit as a patch, in a fresh scratch clone of main at `75f1a19`. The spec already had it as a Finishing item.
- Tests first:
  - the store writes the name and falls back to "you";
  - a hostile name can't break the line or fake a field;
  - a long name is cut and a secret in it dropped;
  - a lesson keeps its command source;
  - `expiry.user_name` reads the project's `git config user.name`, kept apart from this machine's own git identity;
  - an end-to-end Stop hook test, with no repo and then a repo with a name.
  - All of them failed before the code.
- Built it, *mine* on the details:
  - `expiry.user_name(root)` goes through the plugin's existing local, read-only git helper, with its 2-second limit;
  - `store._who` scrubs the name, takes out quotes, `·`, `:` and parentheses, and cuts it at 60 characters;
  - `main.on_stop` passes the name in.
- Updated DECISIONS §6, the README's example and source sentence, and the spec (the item comes out).
- The eval harness's trial projects set `user.name` to "nsit eval", so their rules will read that. The graders only check `said:`.
- The clone's `./test` passed all seven checks.
- Started a fresh reviewer stand-in on the diff. It is still running.

**Files changed:** this entry only, in this checkout. In the scratch clone: `store.py`, `expiry.py`, `main.py`, `test_plugin_store.py`, `test_plugin_expiry.py`, `test_plugin_hooks.py`, `DECISIONS.md`, `README.md`, `notes/spec.md`.

**Where it stands:** built and passing; waiting for the review stand-in.
