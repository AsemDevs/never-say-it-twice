**Their words:**

(none since the last entry; a message came from the slice 3 session, not the person)

**What I did:**

- Slice 3 confirmed it received the shell-block patch (sha256 starting `259ad830`).
  - It will ask its person to confirm the landing call before landing, because a relayed call is confirmed first.
  - It queued the patch behind its stop-ask work, whose fix check is running.
  - Its landing review will focus on the two fixes that had no fix check: the heredoc inside `$( )`, and `sed -ri`/`-Ei`.
- Before that, the Stop hook asked for `./test` in this checkout. I declined, because only work-log entries changed here and a run would stamp slice 3's tree. The passing run is the one on fresh main in the proof clone.

**Files changed:** this entry only.

**Where it stands:** the shell-block unit is waiting on slice 3's landing. Next is the widened tag unit.
