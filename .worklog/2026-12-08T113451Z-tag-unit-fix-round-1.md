**Their words:**

after the guard unit: when a rule is kept, ended or refused, i see nothing in plain words. the only trace on my screen is the raw tag at the end of the reply. when i say a rule ended and the end is refused, the block stays and i am never told. bar: one short plain line on my screen each time a rule is kept, ended or turned down, saying which rule and where it was kept or why it was turned down. prove it on a real screen, and it must add nothing to turns where no rule changed

**What I did:**

- Before that message, the Stop hook asked for `./test` in this checkout. I declined, because only work-log entries changed here and a run would stamp slice 3's tree.
- The tag unit's reviewer stand-in reported 2 bugs and 3 notes. It said it reproduced each with probe scripts.
  - an unclosed unclear tag after a good add, with text after its `>` or a trailing newline, still lost the add;
  - a tag in prose or a code block earlier in the reply blocked a stop whose rule was kept, with a false tell-back;
  - notes: a rule mentioning `<nsit>` was lost, `<nsit` at the very end was unseen, and only the first reason was told when none was kept.
- Fix round 1, tests first. I added 7 tests, which failed. Then the fixes:
  - **`tags.py`:** an unclosed tag that looks like one runs to the reply's end; a new shape outside the closing block is plain text; rejects carry whether they are in the closing block; a broken opening inside a kept tag's text is skipped; `<nsit` at the end counts.
  - **`main.py`:** only closing-block rejects are told back when a rule was kept, and every distinct reason is told when none was.

  Two of my own tests then failed. I narrowed the "looks like a tag" rule and the skip.
- All 775 plugin tests pass, and `./test` in the clone passes all 7 checks after one lint fix. I updated DECISIONS.
- I started a fix-check stand-in in the background. It has not reported yet.
- I noted the person's new request (a plain line on screen when a rule is kept, ended or turned down) as queued after the guard unit. A real-screen proof needs their OK before any run.

**Files changed:** this entry only, in this checkout. In the scratch clone: `solution/hooks/nsit/tags.py`, `solution/hooks/nsit/main.py`, `tests/test_plugin_tags.py`, `tests/test_plugin_hooks.py`, `DECISIONS.md`.

**Where it stands:** the tag unit is waiting for its fix check. Shell block is waiting on the person's call. The plain-line unit is queued after the guard unit.
