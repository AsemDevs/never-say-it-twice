**Their words:**

new unit, lands last after the kept list, so a fresh session finds the right notes fast and CLAUDE.md stays short. read insights/spec.md in the shared trials folder. one patch: move the evals rules from CLAUDE.md into evals/CLAUDE.md and keep one line in CLAUDE.md that still says to ask me before any eval run. rewrite the pointer line as open X when Y. add a memory folder with MEMORY.md and five short true notes as the spec lists, without moving the handoff. never touch the work log block. patch to slice 3

(Also, from slice 3, the landing session, before this: the keytool fix landed as 15ea12f.)

**What I did:**

- I read the spec in the shared trials folder's insights folder, and CLAUDE.md, DECISIONS' "Repo setup", the handoff's header and the repo's hooks.
- **Checks before writing:**
  - nothing in tests, hooks or the eval runner depends on CLAUDE.md's eval lines or line 3;
  - the runner copies only template projects into trials, so an `evals/CLAUDE.md` never reaches a child.
- **Built** in a fresh scratchpad clone of main 53571e9, where the job 4 session's evals/README row had landed:
  - `evals/CLAUDE.md` holds the three eval rules, with the person's quote kept;
  - CLAUDE.md keeps one line: ask before any eval run, and the eval rules load from `evals/CLAUDE.md`;
  - line 3 is now a short intro plus an "Open:" list saying when to open each file;
  - `memory/` holds MEMORY.md and five notes (handoff, work log, eval results, where the person's calls are, traps). Each fact in them comes from a file I read;
  - `notes/handoff.md` stays where it is;
  - a DECISIONS line under "Repo setup" records the call and my details.
- **Checks after:** the work-log block is unchanged (the diff touches no line in it). `./check` has no FAIL. `./test` passes except the git-hooks check, which a clone without `./setup` always fails.
- I started a general agent to check every claim against the repo on the reviewer rules. It is still running, and I don't know its result.

**Files changed:** this entry. In the scratchpad clone insights: CLAUDE.md, DECISIONS.md, evals/CLAUDE.md, and memory/MEMORY.md, handoff.md, worklog.md, eval-results.md, rulings.md, traps.md.

**Where it stands:** in review. Once nothing is open, the patch goes to slice 3 to land last, after the kept list.
