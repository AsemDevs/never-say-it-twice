**Their words:**

(none since the last entry)

**What I did:**

- **The replace form.** The review stand-in found nothing open. It left two notes, recorded in the hand-over README and not acted on: a tab before `=` in an unclosed replace tag, and `<nsit add replace=…>`. I proved the patch on fresh clones of main at `d7df21f` and `f84760f`; it applied cleanly and `./test` passed all seven checks on both.
- **The scrubber operators patch came back.** The slice 3 session refused it: its landing review found that short values after a tight operator, which main dropped, were kept (`password==letmein`). It relayed its person's call: one fix round from me, and anything else a known limit.
  - I added the seven strings it gave as tests first; they failed.
  - The fix: when the value after a tight multi-character operator is too short, it is read again from the operator's second character, as main read it.
  - Added the two known-limit notes it asked for to the README and DECISIONS §15.
  - `./test` passed in my clone, and again on a fresh clone of main at `f84760f` with the patch applied. There was no stand-in review after this round.
- Saved both patches with READMEs in the trials folder (`scrub-gaps` and `replace-form`), and sent both to the slice 3 session to land.

**Files changed:** this entry only, in this checkout. In the scratch clones: `scrub.py`, `test_plugin_scrub.py`, `DECISIONS.md` and `README.md` (scrubber); `tags.py`, `test_plugin_tags.py` and `DECISIONS.md` (replace form). In the trials folder: `scrub-gaps/scrub-operators.patch`, `scrub-gaps/README.md`, `replace-form/replace-form.patch` and `replace-form/README.md`.

**Where it stands:** handed over. The slice 3 session lands both.
