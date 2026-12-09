**Their words:**
after your readme tidy lands, one more small readme unit: check the one line install with --marketplace really works in current claude code, and if not make the two step form the main one. list git as needed and say what happens without it. name the minimum claude code version the hooks need, checked not guessed. say ./test needs ruff at the version in ruff.toml. stay under 130 lines

(Earlier, slice 3's session wrote that the README tidy needs the person's "land readme tidy" before it goes in batch 10.)

**What I did:**
- Started gathering facts only, with no edits, because the unit begins after the README tidy lands.
- The local CLI is 2.1.340. Its `claude plugin install --help` lists `--marketplace <source>`, which adds a marketplace that isn't added yet. That is the shell CLI; whether the in-session `/plugin install` slash command takes it is still open.
- Read how the plugin runs git (one helper in expiry.py). Without git each call answers "can't tell", so:
  - a rule's source says "you" instead of the git user name;
  - branch ends can't be checked;
  - only top-level build folders are skipped when searching for an anchor;
  - a moved file in CLAUDE.md is found only by its name, not through git's rename history.
- ruff.toml pins ruff 0.17.6 (required-version), and ./test fails when ruff is missing.
- Started a researcher agent to check against the docs and changelog whether the slash command takes `--marketplace`, and which Claude Code version each feature the hooks use needs. Its result isn't in yet.

**Files changed:** none except this entry.

**Where it stands:** researching; the README edit waits for the tidy to land.
