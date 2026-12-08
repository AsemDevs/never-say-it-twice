**Their words:**

go on with the plain line scenario. one more case for the ended line: in a fresh session after a rule ended, claude said a rule file is missing because project.md still pointed at it. the work was right, the note is noise

**What I did:**

- I cloned main `a6ab55b` with the plain URL and ran a throwaway probe there, then deleted it.
- After an end, by end tag or by an anchor gone at session start, the rule files and project.md's pointer on disk are always consistent: the emptied file and its pointer both go.
- So the stale pointer likely comes from timing. When a rule ends at SessionStart (an anchor gone, a date passed), the new session has probably already loaded project.md with its pointer. The SessionStart note says only that the rule ended, not that its file went with it, so Claude reports a missing file.
- I asked the researcher agent to confirm from the docs:
  - which hook output field shows a line on the person's screen;
  - whether rule files load before the SessionStart hook runs.

  It is running.

**Files changed:** this entry only. A throwaway probe in the scratch clone, deleted.

**Where it stands:** waiting for the researcher, then the scenario goes to the person.
