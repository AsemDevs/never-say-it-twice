**Their words:** next, readme only, no code: add known limits for a command guard matching only the command as written, so /usr/bin/git push gets past a git push guard, and for text the plugin reads back from its own files reaching claude. add memory/ to the file map as the build's own notes. and copy LICENSE into solution so an installed copy has it. patch and sha to slice 3

**What I did:**
- Made a fresh scratch clone on main `ab933b1`.
- Checked both limits in the code first. The guard matcher compares each simple command's text with the guard's pattern as written, so `/usr/bin/git push …` doesn't match `git push *`. A task rule's text and why (on a cue) and a guarded rule's text and why (in a deny reason) are read from the rule files each time and passed on with no second scrub.
- Added the two Known limits bullets, a `memory/` line in the Repo layout block (the build's own notes, not part of the plugin), and a Licence sentence naming `solution/LICENSE`. I copied `LICENSE` into `solution/`; it's byte-identical, and nothing lists the files under `solution/`.
- The clone's `./test` and a fresh general-purpose reviewer are running.

**Files changed:** in the scratch clone: `README.md`, `solution/LICENSE` (new). In this checkout: this entry.

**Where it stands:** not finished: waiting on the review and `./test` before the patch and sha256 go to slice 3. The eval-results and extensions-table patches wait on the person's word in slice 3's session; the test comments wait for "code patches landed".
