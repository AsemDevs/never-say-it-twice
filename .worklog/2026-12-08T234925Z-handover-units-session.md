# Handover: the small-units session (8–9 Dec), before the pane is cleared

**Their words:** "write a handover entry in the work log now: what you built today, what is landed, what is with slice 3 and what is open. i will clear this pane after it"

**What I did:** wrote this handover. Main (origin) stands at 643bb3e. This session worked as a peer of the landing session ("slice 3: spec gaps and job 3"): it built each unit in its own scratch clone under the system temp area, reviewed it there with general-purpose agents briefed with reviewer.md, and handed slice 3 a patch path in the shared trials folder (`envload/`) with its sha256. It never ran `./test`, committed or pushed in the main checkout.

## Built today, and where each stands

| Unit | What it does | State |
|---|---|---|
| Evals rows round 1 | the "6 more on 6f7dbd6" row's id count; tags named in the scope c follow-up rows | landed (53571e9) |
| Grades kept | the final set's and scope c's grade folders copied to the shared trials folder, `grades-8dec/` | done (not in the repo) |
| Quote refusal | a double quote inside a double-quoted value is refused with that reason | landed (bb602a0) |
| Folder change | a one-file rule the words never named is kept for its folder, told once | landed (a776962); Haiku expiry 6/8 against 2/8, Sonnet 23/24 |
| 1. State rebuild | a broken state.json is rebuilt from the rule files, logged, told once; README says what is lost | landed (ec7ca03) |
| 2. Rule ids | only an id written as an id counts ("Cloudflare R2" doesn't) | landed (ec7ca03) |
| 4. Brace cap | 64 alternatives, depth 8, length 1,000; a stored over-cap guard still blocks | landed (ec7ca03) |
| 3. Notes and marks | old session notes cleaned; a secret prompt's marks from its scrubbed text | landed (d457eec), with two known limits after two rounds (person: "land unit 3 with limit") |
| 5. Allow is not naming | `nsit allow rN` no longer names rN for an end or replace | landed (d457eec) |
| 6. Pipe failure | node's summary lines; `head`/`grep` pipes read for "didn't run" lines only | **with slice 3**, not landed |
| 7. Unpaired ask | at Stop, one ask for a lesson tag when a command that didn't run was followed by another that worked and no tag was tried | **with slice 3**, not landed, stacked on 6 |

## With slice 3 (not yet on main at 643bb3e)

- Units 6 and 7, in this order:
  - `envload/u6-pipe-failure-on-ec7ca03.diff` (sha256 7a2db3f3…);
  - `envload/u7-unpaired-ask-on-u6.diff` (sha256 4b6d373e…).
- Both applied in order on d457eec, and `./test` passed there except the clone's git-hooks check. Main has since moved to 643bb3e; I haven't checked them against that.
- Reviews:
  - unit 7: three rounds, the third approved by the person ("third round pipe and ask"); the last check found nothing open;
  - unit 6: its own fix checks found nothing open, and round 3's shared change was checked clean.
- Slice 3 may ask the person for "land pipe failure" and "land unpaired ask".
- Known limit, in unit 7's DECISIONS bullet: main's `| tail -N` reading knows only bash's "command not found" wording, not zsh's (safe side).

## Open

- Units 6 and 7: landing by slice 3, and their CI. If 643bb3e conflicts, the clone with both is in this session's scratch folder (`u7-rebase`: unit 6 as a scratch base commit, unit 7 uncommitted on top). That folder goes when this session's scratch is cleared, so slice 3's copies of the patches are the ones to keep.
- Unit 3's two known limits (in DECISIONS):
  - a secret in backticks whose opening backtick the scrubber cuts shifts later backtick pairing;
  - a secret with no mention word (`curl -u`, a connection URL, a Bearer token) is digested from raw text.
  - The proposed fix if wanted later: digests from scrubbed text for every prompt, and backticked spans from the raw prompt, dropping any span the scrubber changes.
- Notes left from reviews, all safe side or minor, not acted on:
  - unit 6: grep options with a separate value (`-A 5`), paths and `env` prefixes, and yarn/pnpm's own error lines aren't read;
  - unit 5: shapes that look like a grant but aren't one (`nsit allow r1 r2`, a backticked id) still name the id; a CRLF line, or the deny message copied with its backticks, isn't a grant;
  - folder change: slice 3's three notes (a rule meant for one unnamed file is widened; some path forms such as `#L12` aren't read as naming; any live one-file rule stops widening for that file).
- The audit session's long-run evidence (s04, s04b) is in the shared trials folder under `longrun/`. The person keeps it until hand-in.
- Pending person calls in slice 3's session: whatever it asks for units 6 and 7.

**Files changed:** this entry only.

**Where it stands:** handover written. Nothing is running in this session. Units 6 and 7 are the only work still in flight, and they're with slice 3.
