**Their words:** none since the last entry.

**What I did:**
- The researcher agent reported from the docs and named where its reading fell short.
  - It found the in-session `/plugin install … --marketplace` documented from 2.1.275, and `${CLAUDE_PLUGIN_DATA}` from 2.1.78.
  - It found no introducing entry for the `PostToolUseFailure` event; its earliest mention was 2.1.119.
- To check this myself, I downloaded the official changelog (Claude Code's public GitHub repo, CHANGELOG.md, at 2.1.340) to my scratchpad and found each entry and its version heading:
  - 2.1.78: `${CLAUDE_PLUGIN_DATA}`;
  - 2.1.119: the first entry naming `PostToolUseFailure`;
  - 2.1.275: `/plugin install <plugin> --marketplace <source>`;
  - 2.1.292: the same flag on the shell CLI.
- The one-line install is valid in current Claude Code, so it stays the main form.
- In a second scratchpad clone (main plus the README tidy patch) I edited the README:
  - it lists git as needed and says what's lost without it;
  - it names 2.1.119 as the minimum for the hooks, with the reason;
  - it says the one-line install needs 2.1.275;
  - it says ./test needs ruff at the version ruff.toml pins.
- I added a *mine* entry to DECISIONS with the changelog quotes. The README stays at 126 lines.
- ./test in the clone passed everything except the git hooks check, which fails in any fresh clone.
- Started a stand-in reviewer agent on this unit's diff; its result isn't in yet.

**Files changed:** none here except this entry; in the clone, README.md and DECISIONS.md.

**Where it stands:** in review. The patch will be rebuilt on main once the README tidy lands, then sent to slice 3.
