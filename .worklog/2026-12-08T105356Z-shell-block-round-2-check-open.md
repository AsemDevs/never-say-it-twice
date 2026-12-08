**Their words:**

(none since the last entry)

**What I did:**

- The round-2 fix-check stand-in reported.
  - It said all six round-2 items hold, and the ~150 commands from the earlier check still behave correctly. It ran both test files, which pass.
  - It noted my saved round-1 copy was really the round-2 file, so it compared against round 0 and main. That was my naming slip.
- It found 2 bypasses still open. Both are regressions from main for the plugin's folders:
  - **the commit idiom:** `git commit -m "$(cat <<'EOF' … don't … EOF)" && rm -r …`. The heredoc inside `$(…)` is now masked, so its body isn't stripped, and the apostrophe swallows the rest of the call;
  - **sed spellings:** `sed -ri` / `sed -Ei` (in-place flags combined with others) aren't seen as in-place.
- It also gave 3 notes:
  - a `#` comment with an apostrophe swallows the rest of the call;
  - a `read` variable's whole-call hint gives false denies of writes made elsewhere;
  - `$'…'` and the `'"'"'` quoting trick aren't modelled.
- That is a third round with something still open, so I stopped as I said I would, and am reporting to the person.

**Files changed:** this entry only, in this checkout. Nothing changed in the scratch clone since the last entry.

**Where it stands:** stopped, waiting on the person's call.
