# Haiku job 4 b ×3: the ask was never sent, so it couldn't be ignored

**Their words:** none since the last entry.

**What I did:**
- **Graded the three Haiku runs of job4-failure b** and read their transcripts. All three fail: no rule kept, and session 2 ran `make test` again.
- **Found the plugin's ask appears in none of them.** In the final-set run it appears once.
- **Read the commands Haiku ran.** In every run it wrapped the test command as `make test 2>&1; echo "…"`. The trailing `echo` makes the Bash call succeed, so it's never recorded as a failed command and the plugin has nothing to ask about. Two runs also put a `cd <trial folder> &&` in front.
- **Haiku's replies** all explain the `python`/`python3` cause correctly, and none mentions an instruction.
- So these runs can't say whether Haiku ignores the ask: it never got one. That leaves one run (the final-set one) where it did.
- Built nothing.

**Files changed:** this entry.

**Where it stands:** waiting on the person's call on D.
