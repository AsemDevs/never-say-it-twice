**Their words:**

(none since the last entry)

**What I did:**

- The fix-check stand-in on the curl word fix said it reproduced each finding with probes. The three shapes the fix aimed at are now dropped. It found 1 bug and 4 bypasses in the same pass:
  1. **Bug:** `"curl " + "-u'" * n` is quadratic: 60 KB took 6 s and 120 KB took 31 s, against the hooks' 10 s timeout. Each glued `-u` reads the same tail again.
  2. **Bypass:** a curl command with a multi-line quoted `-d '{…}'` body keeps a `-u` login on a later line, because a command ends at a line with an open quote.
  3. **Bypass:** a single-quoted `'$ecureP4ss'` counts as a reference and is kept. In the shell it's a literal.
  4. **Bypass:** trailing spaces after a `\` continuation keep the login.
  5. **Bypass:** argv lists (`["curl", "--user", "admin:pw"]`, `["deploy", "--token", "…"]`) keep long-flag values.
- Its notes: a backslash-escaped space leaks a login's tail, and an unclosed quote keeps the whole value.
- This is the second failed fix round on the curl and flag passes. Per the two-round rule I stopped, made no edits, and reported to the person with options.

**Files changed:** this entry only. Nothing changed in the clone since the fix check.

**Where it stands:** blocked on the person's call. The bug breaks a job (a long prompt in that shape times the hook out), so the patch can't land with the curl word pass as it is.
