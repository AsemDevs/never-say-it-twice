**Their words:**

two small units after the secrets one, a failing test first for each. one: the session start note about a stale claude md line made claude keep a junk rule "don't rely on Docs/feat-blog" in a turn that only ran the tests, with a said quoting that unrelated prompt. the note must tell claude it is for the person, not a rule to keep, and a tag in a turn that was not nominated must not keep a rule from that note. two: "for now just list which files" set off the ask for how long a rule holds, though for now was about the task. only ask when the time words are about the rule. patch and sha to slice 3

**What I did:**

- The secrets unit (client `-p`, URL user part, `DB_PASSWORD = letmein`) is stopped after two failed rounds on the same problem.
  - The round 1 fix check found a line break inside a quoted argument (multi-line SQL in `-e "…"`) still hides the client name, so the password after it is kept. Round 1 had fixed the same thing for `;`, `|` and `&`.
  - Its notes: an all-digit mysql password is kept (read as a port), and some port-mapping shapes still lose text.
  - I saved the state as cli-url-secrets-r1-STOPPED-on-1a92846.patch (sha256 5fba02e8…e0509) in the cli-url-secrets folder of the shared trials folder. Nothing went to slice 3.
- Unit A (stale note), in a clone of main ec7ca03:
  - Failing tests first. Getting a fixture main really kept took four tries, because the hand-written duplicate check refuses short rules naming the same path.
  - The session-start line now ends "This is for the person, not a rule to keep: add no tag for it."
  - `main._not_from_stale_note` drops, in a non-nominated turn, an add tag that names a stale thing.
  - The stand-in review found 2 bugs (other forms of the name got through; the plugin's own lesson about the stale command was dropped) and 1 note (the person's own words dropped silently). Fix round 1, test first (4 failures): every form the note gives, lessons kept, and a name the prompt itself names kept.
  - All 1293 tests and lint pass. A fresh fix check is running.
- Unit B (time words), in a second clone of ec7ca03:
  - Failing test first. A plain word overlap was too blunt: it broke an existing "That holds while OLD_LOG …" case.
  - Final design: condition words (`until`, `while`, …) always ask. For loose ones only (`for now`, …), the prompt note keeps per-sentence digests, and the stop's end ask goes only when the sentence closest to the rule holds them.
  - The prompt-hook fixture changed for 2 prompts. A one-off scratchpad script showed only the new note field differs, and I re-recorded the fixture with the repo's script.
  - All tests and lint pass. A stand-in review is running.
- I didn't run ./test in this checkout when the untested-stop hook asked. My only changes here are work-log entries, and slice 3's in-progress landing work is in the tree; I said so.

**Files changed:** this entry. In the trials clones: the stale-note clone (handwritten.py, main.py, tests/test_plugin_stale_note.py new, tests/test_plugin_handwritten.py, DECISIONS.md) and the lasts clone (main.py, nominate.py, tests/test_plugin_end_ask.py, tests/fixtures/prompt_hook_main.json, DECISIONS.md). In the trials folder: the stopped secrets patch.

**Where it stands:** blocked on the person for the secrets unit (two failed rounds). Units A and B are in review.
