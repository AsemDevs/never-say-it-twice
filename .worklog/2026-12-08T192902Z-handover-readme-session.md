**Their words:**

write a handover entry in the work log now: what you built today, what is landed and what is still with slice 3, and what is open. i will clear this pane after it and start a new unit from that entry

**What I did:**

- I checked main and CI before writing:
  - main is feaf933 (the comments pass landed after my last patch);
  - the pass-rule line, 9b59659, passed both CI checks, `ci` and `check`;
  - the memory notes patch still applies on feaf933 (`git apply --check`), and no file it touches changed since its base.
- I wrote this hand-over.

**Hand-over for a fresh session** (this pane: "the README pass session"):

- **Main** on origin is feaf933. The local main checkout belongs to slice 3, the landing session ("slice 3: spec gaps and job 3"; its socket is 51196 in the cc-socks folder under the system tmp folder). Don't run `./test` there: it records the tested tree slice 3's landing check reads. Build in a scratchpad clone and send patches.
- **How units went today:**
  - each was built in a scratchpad clone of main, test first where code changed;
  - each was reviewed by a fresh general agent on the reviewer rules (the person: "review your units in your own clone with a general agent on the reviewer rules. don't start the reviewer agent in the main checkout");
  - each was sent to slice 3 as a patch in the shared trials folder's reminder-fix folder, with its sha-256 and base;
  - slice 3 runs the real landing review, commits and pushes.
- **Landed today from this session:**

  | What | Commit | CI |
  |---|---|---|
  | README pass: order, Extensions with their tests, six known limits (2 rounds after slice 3's landing review) | a2ae33a | landed, CI not checked by me |
  | The full set's results in "How it was tested" | ebde9aa | landed, CI not checked by me |
  | Keytool's password flags lose their value (narrow single-dash fix) | 15ea12f | `ci` and `check` passed |
  | The pass rule: 2 of the first 3 valid runs | 9b59659 | `ci` and `check` passed |

- **Still with slice 3:**
  - **The memory notes unit:** `memory-notes-split-on-53571e9.patch`, sha-256 ce743a1f45a49a924460442522019ad4ba428d0fa9239719ef3ece309e6144d4. It applies on feaf933. It lands last, after the kept list (the person's order). It holds:
    - the eval rules moved to `evals/CLAUDE.md`, with one ask-first line left in CLAUDE.md;
    - CLAUDE.md's pointer line rewritten as "Open: X when Y";
    - CLAUDE.md's Commits bullets split one rule each;
    - `memory/MEMORY.md` with five notes: handoff, worklog, eval-results, rulings, traps;
    - a DECISIONS "Repo setup" line.

    A general agent's review found nothing open, and two of its notes are fixed. The split was added after that review and wasn't reviewed separately; slice 3's landing review covers it. The earlier `memory-notes-on-53571e9.patch` is superseded.
- **Parked, not for landing**, all in the reminder-fix folder:
  - `single-dash-flags-PARKED.patch`: the wide single-dash try;
  - `clear-values-PARKED.patch`, `box1-name-parts-PARKED.patch` and `box2-command-lines-PARKED.patch`;
  - `box3-scrubber-notes-UNREVIEWED.patch`. Its keytool part landed as 15ea12f, and its 466-line bar landed with it.
- **Open:**
  - when slice 3 says the memory unit has landed, report its CI: `gh run list --commit <full sha>`, then `gh run watch <id> --exit-status`;
  - the video link in README.md is still "to come";
  - the person's calls today that still stand:
    - "keep -S", at its stated cost (DECISIONS §17);
    - "yes limits out" (TMPDIR, the hanging start-up file and secret c stay out of the README);
    - "leave the short ones" (keytool passwords of 6-7 plain letters stay a known limit, §15);
    - scope c recorded as 7 of 12 against 11 of 12, "pointing at the unit, not proven", with the reminder unit left as landed;
    - "job 4 adds the row", done as 53571e9.

**Files changed:** this entry only.

**Where it stands:** handed over. Only the memory unit is in flight, with slice 3; nothing else of mine is queued.
