**Their words:**

none since the last entry. This reply finishes that unit with the blind-set result.

**What I did:**

- **The blind set:** a fresh general-purpose agent wrote it with no tools and no sight of the checks, scenarios or repo, and labelled it.
  - Set A: 40 two-message cases, 20 "that_file" and 20 "wider".
  - Set B: 40 corrections, 20 "kind_of_work" and 20 "every_change".
  - I saved it as returned and scored the frozen checks on it once.
- **Check A** (a one-file scope when the message names no file): fires on 13 of 20 "wider" and 7 of 20 "that_file".
  - The wrong fires are rules about the file, said as "this one", "that notebook" or "in here".
  - The misses name another file or a folder ("src/lib/retry.ts", "server/", "theme.css").
- **Check B, as frozen** (a "*" scope while the message speaks of a kind of work): fires on 4 of 20 "kind_of_work" and 3 of 20 "every_change". That separates nothing.
  - Post hoc, not blind: the markers alone hit 10 of 20 and 7 of 20.
  - The correction-word gate hits 8 of 20 kind-of-work and 14 of 20 every-change, so it works against B.
- **My conclusion:**
  - B has no keep-time word signal.
  - A is a weak signal, usable only as an ask whose wrong fires cost one turn. That's the person's call.
- I built nothing in the plugin.

**Files changed:** none in the repo except this entry. The checks, blind set and scorers are in my scratch folder.

**Where it stands:** waiting for the person's call on A. B is dropped unless they want another angle.
