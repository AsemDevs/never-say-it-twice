**Their words:**

no second batch from this session yet. write a handover entry in the work log now: what you built today, what is landed, what is with slice 3 and what is open. i will clear this pane after it

**What I did:**

Handover for the "kept list" session. Main is at ec7ca03 as I write this. The clones and patches named below are in the shared trials folder.

*Landed (built here, landed by slice 3 with the repo's `reviewer`):*
- **b30227e, `/nsit-rules`.** It shows every kept rule as one read-only table, also as `/never-say-it-twice:nsit-rules`. It was cut from the parked skills patch: rules only, remember dropped.
  - The prompt hook treats the command line apart: a new turn that keeps nothing, with no note, the proposal window closed, and no word after the command read.
  - Every other prompt is pinned byte for byte by a recorded fixture (`tests/prompt_hook_outputs.py`).
  - Renamed from `rules` after a probe showed a bare `/rules` runs a plugin skill.
  - `Read` in the skill is scoped to the plugin's two folders.
  - Proof: Sonnet runs, by hand and never scored, passed.
- **ab933b1, job 2 fixes:**
  - top-level build output (dist, build, target, .next, vendor, coverage) is never where an anchor moved, and the anchor's own folder is kept;
  - the end ask and the wide-scope ask judge what was kept;
  - a task rule's why stops at its source;
  - a hand-written line is never pointed at a build copy.

*With slice 3, not landed:*
- **stale-rename**, the person's 9 Dec ask from a real project: `Docs/feat-blog` renamed to `Docs/blog`, and CLAUDE.md offered no fix.
  - Patch `stale-rename-on-1a92846.patch`, sha256 b9956a29aa56cdd7bff98b2dc4799c65a9fde83a148df2ce4c98f7f3ae92902e, staged in the clone `stale-rename-r3`.
  - On ec7ca03 a plain apply fails at one README spot, but `git apply --3way` applies every file cleanly. `./test` has not been rerun on ec7ca03.
  - What it does:
    - a path git saw renamed, if certain (a file never reused, or a folder that moved whole), gets "replace with the new path";
    - a gone path always gets "remove this line", with how to rewrite instead (`reject N`, then ask Claude);
    - a later replace closes a stale remove pending on the same line.
  - Review: 3 bugs, then fix round 1 (1 new bug), then fix round 2; the last check found nothing open. Two rounds used.
  - Slice 3 is waiting for the person's own word in its session: "land stale rename".

*Open:*
- **Stale-rename known limits**, from its last fix check:
  - a file name with `"`, `\`, a tab or a newline is still quoted by `git ls-tree`, so a folder holding one can be taken for a whole move (reading `ls-tree -z` would close it);
  - a folder renamed in the same commit as a file inside it names nothing (a safe miss);
  - a rename not yet committed isn't seen.
- **Job 2 fixes' known-limit notes** from slice 3's landing review:
  - one shared "complete" flag across a review's anchors, so a too-big file in one anchor's own dist/ can make later anchors "unknown";
  - BUILD_DIRS differs from handwritten.py's generated list and matches lowercase names only;
  - a real top-level build/ or vendor/ holding source counts as gone, per the person's "top level only" call.
- **`/nsit-rules` follow-ups** the person hasn't decided:
  - a probe of a command ending at a no-break space or U+2028 ("yes probe nbsp"): the narrowed match could take the unsafe side there;
  - a probe of a symlink under a scoped folder ("yes probe symlink");
  - the no-denials run doesn't prove the scoped Read rule itself resolves.
- **The person's rule** (9 Dec): every clone, mine and my reviewers', goes under the shared trials folder, never the system temp folder.

**Files changed:** this entry only. Nothing in this checkout was edited by this session apart from work-log entries.

**Where it stands:** handed over. Next: the person's "land stale rename" in slice 3, then that landing's CI; the open items above wait for the person's calls.
