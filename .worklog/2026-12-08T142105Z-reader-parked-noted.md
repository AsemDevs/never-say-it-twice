# Reader parked (from the job 4 session)

**Their words:** none since the last entry.

**What I did:**
- The job 4 session told me the reader is parked, so there's no patch to land. As it reports it: its round 2 review found 4 bugs and 1 bypass, and the person's call was to park it. It also reported a bug already on main: in `ls && TOKEN='my secret' make test`, `secret' make test` is kept as the command, so part of a quoted value is kept. It is taking that to the person itself; it isn't a request to me.
- I took the reader out of the landing queue. The shell-check review is still running.

**Files changed:** this entry.

**Where it stands:** waiting for the shell-check review. The queue is now shell check, the said line, then plain line.
