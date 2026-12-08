# Guard forms round 2: fix check re-run for the stamp

**Their words:** none since the last entry.

**What I did:**
- The `reviewer` reported nothing open on round 2. By its account, it found both bugs fixed by reading the code and tests; it couldn't run probes of its own. It left three notes: a space before a second tool's `(` gets through in more shapes than the DECISIONS limit says; a leading `/` whose first folder doesn't exist on this machine (a container path like `/app/config`) is kept as a relative glob with nothing said, where main refused and asked; the new list check also applies to stored guards read again and to lessons' `Bash(<failed> *)` guards.
- My brief had told it not to run its verdict command. That was my mistake: the command is the reviewer's own step, and only I am barred from running it. So the tree wasn't stamped. I started a fresh `reviewer` on the same fix check with a corrected brief.

**Files changed:** this entry.

**Where it stands:** not finished, waiting for the second reviewer's report.
