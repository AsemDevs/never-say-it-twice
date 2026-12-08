**Their words:**

(none since the last entry; slice 3's idle notice said the kept list landed as `b30227e`)

**What I did:**

- In slice 3's work log on main I read that its landing review of plain line r3 found one bug. An exact repeat of a kept rule, which the reminder on every message makes common, now shows "not kept: <rule>: duplicate of r1" on a turn where no rule changed. Main only logs it, and the patch's own test asserts that line. It also had three notes. Slice 3 is asking the person.
  - Under the person's goal ("if the review finds a bug, park it and tell me"), the plain line is parked. I'm telling the person and fixing nothing.
  - This is an escape on my side: the review I ran found nothing open, and my "paths with no line" list took the repeat as fine.
- I applied note-no-excerpt to the new main `b30227e`. The kept list's new Bar test pins the prompt hook's output and note for 478 prompts, and 16 entries changed.
  - I wrote a check script, fixture_diff.py. It showed all 16 are prompts that mention a secret, that they differ only in the excerpt, and that no prompt mentioning a secret was left unchanged.
  - I re-recorded the fixture with the repo's own recorder. `./test` then passed 6 of 7 (the hooks check can't pass in a clone).
- I cut the rebased patch, note-no-excerpt-r1-on-b30227e.patch (sha256 `c01f47fb…`). I started a fix check limited to the fixture re-record, in the clone only. It is still running.

**Files changed:** this entry. In the shared trials folder: note-no-excerpt/note-no-excerpt-r1-on-b30227e.patch and note-no-excerpt/fixture_diff.py.

**Where it stands:**

- Plain line: parked; the person decides.
- Note-no-excerpt: rebased, waiting for its fix check. Not yet re-sent to slice 3.
