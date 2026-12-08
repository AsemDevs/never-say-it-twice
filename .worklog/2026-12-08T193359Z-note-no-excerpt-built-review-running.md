**Their words:**

new unit, small, goes ahead of everything at slice 3: when my prompt mentions a secret, the session note in the plugin data folder still stores the excerpt, so a secret said in plain words stays on disk between sessions. when mentions secret is true, store no excerpt. failing test first, check nothing reads it then, fix the readme limit line to match. patch and sha to slice 3

**What I did:**

- In a scratch clone of main `feaf933`, I wrote the tests first:
  - a prompt that mentions a secret keeps no excerpt in the session note, in two cases (the value inside and outside the excerpt);
  - a control: a prompt with no secret word keeps its excerpt.
  - Both secret cases failed on main: the note on disk held "hunter2".
- I reworded one existing test's prompt. The `.env` test said "mail password", so its note now keeps no excerpt; it now says "mail relay", so it still tests the `.env` pass.
- The fix, in main.py's `on_prompt`: when `mentions_secret` is true, the note's excerpt is `store.NOT_QUOTED`. I chose the marker over an empty string because the store refuses a rule with no source and the note loader needs a string.
- I checked the readers. Only two read the excerpt (the said line and an `end` tag's why), and both already show the marker for such a prompt. The other note readers use only its prompt_id, nominated, restated and kept fields.
- Docs:
  - README: the secrets limit line and the data-folder table row now match;
  - DECISIONS: the "costs" line is updated, and the change is recorded as the person's call, with how as *mine*.
- `./test` in the clone: 6 of 7, with the hooks check failing as it must in a clone.
- The plain line patch still applies on top of this one with `--3way` (a plain apply fails on README context).
- I started one general-purpose reviewer, briefed with reviewer.md, working in the clone only. It is still running.

**Files changed:** this entry. In the shared trials folder: note-no-excerpt/note-no-excerpt-on-feaf933.patch (sha256 `a76b92f4…`).

**Where it stands:** waiting for the review before sending to slice 3.
