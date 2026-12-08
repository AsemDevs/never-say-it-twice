**Their words:**

keep parked. yes reviewer line. yes digest line

write a handover entry in the work log now: what you built today, what is landed, what is with slice 3 and what is open. i will clear this pane after it

**What I did:**

- I noted the person's three calls: the plain line stays parked, and the reviewer line and the digest line are approved. Neither line is written yet; both are below.
- The own-parts fix round 1 is built and passes `./test`. I did not start its fix-check review, since the pane is about to be cleared.
- I wrote this hand-over.

**Files changed:** this entry. In the shared trials folder: own-parts/own-parts-r1-on-3751c87.patch and own-parts-r1-on-a9ae3c2.patch.

**Where it stands:** hand-over for a fresh session. Nothing is running.

---

## Hand-over (8 Dec, 20:35 UTC; main at `a9ae3c2`)

### How work goes here

- Build in a scratch clone (`git clone -q https://github.com/AsemDevs/never-say-it-twice.git <scratch>/<name>`), never in the live checkout: slice 3 lands there.
- Tests first. `./test` in a clone passes 6 of 7; "git hooks are on" can't pass in a clone, and the person accepts that ("yes six of seven").
- Review with a general-purpose agent briefed with `.claude/agents/reviewer.md`, working in the clone only. Then put the patch and its sha256 in a folder under the shared trials folder, and send both by SendMessage to the session "slice 3: spec gaps and job 3". Slice 3 lands, commits, pushes and reports CI.
- Main moves often. Before sending, re-apply on the newest main and cut the patch against it.

### Landed today, from this session's work

- Comments pass round 1: `3f83db8`.
- Shell comments (run.sh): `feaf933`.
- Note keeps no excerpt when the prompt mentions a secret: `3751c87`. It went in as r1, with the kept list's prompt-hook fixture re-recorded (16 entries) and proved by note-no-excerpt/fixture_diff.py.

### Parked (the person's call: "keep parked")

- **The plain line** (plain-line/plain-line-r3-on-feaf933.patch). Slice 3's landing review found a bug: an exact repeat of a kept rule shows "not kept: <rule>: duplicate of r1" on a turn where no rule changed. It also no longer applies to main cleanly (a main.py conflict since `b30227e`). This was an escape: the review I ran found nothing open.

### Open: built, not yet reviewed or sent

- **Own files, each part by itself** (the person: "judge each part of a joined command by itself").
  - Round 1 patch: own-parts/own-parts-r1-on-a9ae3c2.patch, sha256 `5b9f37bbaf0f9c0e845d92dac5be822556818c03191381485d6f2faa4d097ffc`. It applies to `a9ae3c2`, and `./test` there passes 6 of 7. The clone is in the scratch folder as `own3`.
  - Round 0's review found 1 bug and 2 bypasses:
    - before Python 3.9.x, a glob like `.[z-a]` crashed the check, and the crash let the call through;
    - `git grep --op=…` got past;
    - `../.claude`, `~/x/.claude`, `.claude/{rules,x}` and `.claude/./rules` with a `$` got past.
  - Round 1 fixes all three, each with a test:
    - a word names a folder wherever `.claude` sits in it, and brace lists are expanded;
    - a pattern Python can't compile counts as a match (tried on /usr/bin/python3 3.9.6);
    - option prefixes are caught.
  - It also takes two of the review's notes, so `find` without actions, `test`, `[`, `du`, `stat`, `mkdir` and redirects to /dev/null or `&N` count as looks.
  - **Next:** a fix-check review of round 1 only. This is fix round 1 of 2: if the fix check finds more, stop and report to the person (CLAUDE.md: two failed rounds).

### Open: approved by the person, not yet written

- **Reviewer line** ("yes reviewer line"). It goes in `.claude/agents/reviewer.md` as a docs patch for slice 3, merged into an existing line if one fits: "When a unit adds output to a hook path, check every outcome that reaches that path, including ones newer on main, against the person's stated bar." The escape it answers is the plain line's repeat bug.
- **Digest line** ("yes digest line"). The README secrets limit line (README:112, "the rule file and the session note … don't keep your words then") should also say that the note keeps short digests of each word (prompt_marks, 12 hex, unsalted), so a guessed secret can be checked against them. README:97 describes the digests, and DECISIONS already lists this as a known limit.
- Both can go to slice 3 as one docs patch.

### Other notes from reviews (not acted on)

- **Plain line:**
  - assertQuiet now accepts a systemMessage alone, so only one test checks that a run where no rule changed adds nothing;
  - a repeated closing block shows a second line;
  - the missing-file note also fires for a header-only project.md.
- **Own files:** `tar … --exclude=.claude` and the like are refused (written in DECISIONS as a known limit).
- **Paths with no plain line,** listed for the person, never fixed:
  - an add's guard left off because the words forbid nothing;
  - a guard carried by a replace and then refused;
  - proposals settled with no rule change;
  - a Stop with no note.

### Scratch

The scratch folder (session temp) holds the clones `pl`, `ex`, `ex2`, `own`, `stack2`, `own3`, and the scripts checks/fixture_diff.py and checks/old_python.py. A reboot may clear it. Everything that matters is in the shared trials folder or on main.
