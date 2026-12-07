**Their words:**

before you prove the README patch, bring it in line with main at 0bc5458: all six jobs are built, a merged branch now ends its rule by itself, the plugin edits CLAUDE.md on an accepted proposal, and duplicates are caught by word overlap. drop the work in progress status. also fix the marketplace description, it names jobs 1 and 6 only

**What I did:**

- The Stop hook asked for `./test` in this checkout. I declined, because a run here would stamp the slice 3 session's tree, and pointed to the clone's passing run.
- The slice 3 session told me job 5 had landed (main at `0bc5458`, CI green), with the merged-branch change. It asked for the README patch to be built on that commit.
- Cloned main fresh at `0bc5458`. The saved patch no longer applied, so I applied it three-way and resolved the four conflicts by hand:
  - table rows: jobs 2 to 4 from my patch, job 5's row from main;
  - sections: job 5's section moved after jobs 2 to 4;
  - the "Never touched" line: merged;
  - Known limits: merged.
- Brought it in line with the new code and the person's message:
  - **Merged branches:** a merged branch now ends its rule by itself. There is a new bullet on when it is asked about instead, and the old "never ends on its own" limit is replaced with the cases that still ask.
  - **Stale lines:** stale `CLAUDE.md` lines now also become proposals (an edit only when the stale text is on its line exactly once).
  - **Duplicates:** job 1's step now says duplicates are caught by word overlap.
  - **What it writes:** the `state.json` and `.lock` rows now include branch records and proposals.
  - **Status:** the work-in-progress banner is dropped.
  - **Plugin description:** rewritten in the marketplace entry and the plugin manifest to cover all six jobs.
  - **Whitespace:** two blank lines with trailing spaces fixed.
- The clone's `./test` passed all seven checks.
- Started a fresh review stand-in on the new and changed lines. It is still running.

**Files changed:** this entry only, in this checkout. In the scratch clone: `README.md`, `notes/spec.md`, `.claude-plugin/marketplace.json`, `solution/.claude-plugin/plugin.json`.

**Where it stands:** waiting for the review stand-in. Then I save the patch, prove it on a fresh clone of main, and hand it to the slice 3 session.
